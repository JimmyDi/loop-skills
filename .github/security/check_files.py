"""Check paths and image metadata in each outgoing commit."""

import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile


IMAGE_TYPES = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}
HOME_PATH = re.compile(r"(?:/(?:Users|home)/|[a-z]:[\\/]+Users[\\/]+)[\w.-]+", re.I)
EMAIL = re.compile(r"\b[\w.%+-]+@[\w.-]+\.[a-z]{2,}\b", re.I)
PUBLIC_DOMAIN = re.compile(r"(?:users\.noreply\.github\.com|example\.(?:com|net|org))", re.I)
PRIVATE_TAGS = {
    "artist", "author", "by-line", "byline", "cameraownername", "city", "contact",
    "country", "creator", "creatorcontactinfo", "credit", "location", "ownername",
    "province-state", "region", "sublocation", "serialnumber", "bodyserialnumber",
    "lensserialnumber", "personinimage", "ciadrctry", "ciadrregion", "ciadrcity",
    "ciadrextadr", "ciadrpcode", "citelwork", "ciemailwork", "phone", "telephone",
    "mobile", "email", "postalcode", "streetaddress",
}


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def local_file(path):
    name = path.name.lower()
    return (
        name == ".ds_store"
        or any(part.lower() == ".loop" for part in path.parts)
        or (name.startswith(".env.") and name != ".env.example")
        or name == ".env"
        or path.parts[0] in {"output", "outputs", "reports"}
        or name.endswith(
            (".log", ".tgz", ".sqlite", ".sqlite3", ".sqlite-wal", ".sqlite3-wal",
             ".sqlite-shm", ".sqlite3-shm")
        )
        or path.parts[-3:] == ("assets", "watermark", "watermark.txt")
    )


def private_metadata(tags):
    for key, value in tags.items():
        group, _, tag = key.rpartition(":")
        group = group.split(":", 1)[0].lower()
        tag = tag.lower()
        if tag in {"warning", "error"} and group == "exiftool":
            raise ValueError("could not read image metadata")
        if tag == "sourcefile" or group in {"system", "exiftool"} or (group == "file" and tag != "comment"):
            continue
        if value in (None, "", [], {}):
            continue
        if group == "gps" or tag.startswith("gps") or tag in PRIVATE_TAGS:
            return True
        text = str(value)
        if HOME_PATH.search(text) or any(
            address.lower() != "noreply@github.com"
            and not PUBLIC_DOMAIN.fullmatch(address.rsplit("@", 1)[1])
            for address in EMAIL.findall(text)
        ):
            return True
    return False


def inspect_image(commit, path, extension, scratch):
    image = scratch / ("asset" + extension)
    with image.open("wb") as destination:
        subprocess.run(
            ["git", "cat-file", "blob", f"{commit}:{path}"], stdout=destination,
            stderr=subprocess.DEVNULL, check=True,
        )
    result = subprocess.check_output(
        ["exiftool", "-json", "-a", "-G1:4", str(image)],
        stderr=subprocess.DEVNULL, timeout=20,
    )
    (tags,) = json.loads(result)
    if IMAGE_TYPES[extension] not in {
        value for key, value in tags.items() if key.endswith(":FileType")
    }:
        raise ValueError("could not verify image type")
    return private_metadata(tags)


def check(revisions):
    findings = set()
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        for commit in git("rev-list", *revisions).decode("ascii").splitlines():
            raw = git("diff-tree", "--root", "-r", "-m", "--no-renames", "--no-commit-id",
                      "--name-status", "-z", commit)
            fields = raw.split(b"\0")[:-1]
            paths = {path.decode("utf-8", errors="surrogateescape")
                     for status, path in zip(fields[::2], fields[1::2], strict=True) if status != b"D"}
            for path in paths:
                relative = PurePosixPath(path)
                if local_file(relative):
                    findings.add((commit[:12], "local-only or high-risk file"))
                extension = relative.suffix.lower()
                if extension in IMAGE_TYPES and inspect_image(commit, path, extension, scratch):
                    findings.add((commit[:12], "personal information in image metadata"))
    for commit, category in sorted(findings):
        print(f"{commit}: {category}", file=sys.stderr)
    return int(bool(findings))


if __name__ == "__main__":
    try:
        sys.exit(check(sys.argv[1:]))
    except (OSError, ValueError, subprocess.SubprocessError):
        print("File or image metadata check could not complete. Verify Git, Python and ExifTool.",
              file=sys.stderr)
        sys.exit(2)
