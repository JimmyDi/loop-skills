"""Exercise the commit scanner against synthetic paths and real PNG metadata."""

from pathlib import Path, PurePosixPath
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

from check_files import local_file, private_metadata


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


def png(text):
    return b"".join((
        b"\x89PNG\r\n\x1a\n",
        chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)),
        chunk(b"tEXt", text),
        chunk(b"IDAT", zlib.compress(bytes(4))),
        chunk(b"IEND", b""),
    ))


def git(target, *args):
    return subprocess.check_output(
        ["git", "-c", "user.name=fixture", "-c", "user.email=noreply@github.com",
         "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", *args],
        cwd=target, text=True, stderr=subprocess.PIPE,
    ).strip()


class CheckFilesTests(unittest.TestCase):
    def test_local_files(self):
        for path in (".env.local", "skill/.loop/state", "fixture.sqlite3", "reports/run.txt"):
            self.assertTrue(local_file(PurePosixPath(path)))
        self.assertFalse(local_file(PurePosixPath("skill/.env.example")))
        self.assertFalse(local_file(PurePosixPath("skills/reports/SKILL.md")))

    def test_metadata_fields(self):
        self.assertTrue(private_metadata({"GPS:GPSLatitude": 0}))
        self.assertTrue(private_metadata({"XMP-dc:Copy1:Creator": ["Synthetic handle"]}))
        self.assertTrue(private_metadata({"XMP-xmp:CreatorTool": "/Users/" + "fixture/tool"}))
        self.assertFalse(private_metadata({"IFD0:Make": "Synthetic camera"}))
        self.assertFalse(private_metadata({"SourceFile": "/home/" + "fixture/asset.png"}))

    def test_embedded_png_metadata_in_commits(self):
        checker = Path(__file__).with_name("check_files.py").resolve()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            asset = target / "sample.png"

            def commit_image(text):
                asset.write_bytes(png(text))
                git(target, "add", asset.name)
                git(target, "commit", "-qm", "Add synthetic asset")
                return git(target, "rev-parse", "HEAD")

            def scan(revision):
                return subprocess.run(
                    [sys.executable, str(checker), revision], cwd=target, capture_output=True,
                    text=True, check=False,
                )

            git(target, "init", "-q")
            clean = commit_image(b"Comment\0Synthetic fixture")
            self.assertEqual(scan(clean).returncode, 0)
            private = commit_image(b"Author\0Synthetic name")
            result = scan(f"{clean}..{private}")
            self.assertEqual(result.returncode, 1)
            self.assertIn("personal information in image metadata", result.stderr)
            self.assertNotIn("Synthetic name", result.stderr)
            self.assertNotIn(asset.name, result.stderr)

    def test_removed_line_in_shared_scan(self):
        source = Path(__file__).parent
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            security = repo / ".github" / "security"
            security.mkdir(parents=True)
            for path in ("scan.sh", "gitleaks.toml", "check_files.py"):
                (security / path).write_bytes((source / path).read_bytes())
            git(repo, "init", "-q")
            asset = repo / "sample.txt"
            marker = "fixture@" + "example.invalid"
            asset.write_text(f"-- contact {marker}\n")
            git(repo, "add", asset.name)
            git(repo, "commit", "-qm", "Seed synthetic base")
            base = git(repo, "rev-parse", "HEAD")
            asset.write_text("safe replacement\n")
            git(repo, "commit", "-qam", "Remove synthetic marker")
            head = git(repo, "rev-parse", "HEAD")
            result = subprocess.run(
                ["bash", ".github/security/scan.sh", f"{base}..{head}"], cwd=repo,
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Sensitive data detected", result.stderr)
            self.assertNotIn(marker, result.stderr)
