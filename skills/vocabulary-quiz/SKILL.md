---
name: vocabulary-quiz
description: Create English vocabulary fill-in-the-blank videos with a spoken prompt, a 3–2–1 countdown, and a spoken answer reveal. Use when asked to plan, render, or resume a vocabulary countdown quiz, optionally with a companion worksheet PDF.
---

# Vocabulary Quiz

Read [the workflow reference](references/workflow.md) for question design, rendering, recovery, and file handoff. Rendering requires Media MCP 0.4.1 or later with the tools for the requested outputs. Prefer servers that advertise wait_media_job.

1. Draft 1–20 questions, defaulting to five. Show the blank sentence, answer, completed sentence, learner translation and highlight, IPA, and exact spoken prompt for each question. Confirm inferred questions and production settings together before generation. For an explicit retry of an approved draft, resume with its settings and reusable media.
2. Discover the Media tools with Loop Codemode. Confirm a delivery path and follow the [Media preflight and setup](references/workflow.md#media-preflight-and-setup) for the remaining steps. A preflight-only request ends with a readiness report.
3. Generate one PNG and two MP3s per question. Use the spoken prompt for question audio and the completed sentence for answer audio. Keep each result with its question and role. Submit video with `create_vocabulary_quiz_video` and a requested PDF with `submit_vocabulary_quiz_pdf`. Use each tool’s returned files directly when ready. For active jobs, follow the reference’s wait and retry rules. Skip the renderers for media-only requests.
4. Verify the requested files. In Loop sessions with `artifact`, group the MP4 and PDF together using local registration or a supported remote import. For media-only output, name and batch the files as described in the reference.
