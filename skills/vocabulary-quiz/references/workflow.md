# Vocabulary quiz workflow

## Draft and review

Write short sentences that fit a vertical card and make the intended answer unambiguous. Use the requested learner language or infer it from the conversation. Ask during draft review if the learner language is unclear and affects the result.

- Put exactly one `____` in `sentenceWithBlank`. Replace the blank with `answer` in `sentenceWithAnswer`.
- Translate the entire completed sentence into `supportingTranslation` without a blank. Set `supportingTranslationAnswer` to the exact phrase within that translation to highlight throughout the card.
- Write answer-only IPA between slashes in `phonetic`.
- For a blank followed by words, write a natural `questionSpeechText` that matches the sentence's person, tense, and meaning. For a blank followed only by punctuation or whitespace, speak the sentence prefix. Spoken prompts omit the answer and blank marker.

Show a numbered Markdown list of questions with labeled fields and a single consolidated review. In Loop, use `request_user_input` when available for simple choices such as confirming, revising, or regenerating the draft. Present the full draft in chat.

## Production settings

| Setting | Default and options |
| --- | --- |
| Images | 512×512, mixed cutout and scene. Offer 768×768 or all cutouts when useful. |
| Voice | `en-US-JennyNeural` at `-10%`. Alternatives include `en-GB-SoniaNeural` at `-10%` and `en-US-GuyNeural` at `-5%`. |
| Output | 1080×1920 MP4 at 30 FPS with a companion PDF. Offer 720×1280, video only, or media only. Honor the requested output. |
| Watermark | Personal default is **none**. A personal copy of this reference can set a different default here. |

- For isolated objects, send `stylePreset: "cutout"` and `transparentBackground: true` to `generate_image`. Prompt for one complete, centered subject with readable edges and use `imagePresentation: "contain"` when rendering.
- For scenes that teach an action, location, or relationship, use `stylePreset: "scene"` and `imagePresentation: "photo"`. Keep the answer subject prominent and preserve the context needed to interpret the sentence. Specify viewpoint, orientation, and contact points when they matter. Avoid competing objects and written labels.
- Call `generate_speech` with the approved voice and rate for both clips. Use `questionSpeechText` and `sentenceWithAnswer` as the respective `text` inputs.

### Watermark

Use the current request's watermark preference first. If the user leaves it unspecified, use the personal default above. Omit `style.watermark` when the result should have no watermark. For a watermark, pass `style.watermark.text` with 1–64 characters of single-line text. Video and PDF are separate calls, so apply the field only to the outputs the user wants marked. Show the resolved choice with the draft settings.

## Media preflight and setup

- Before generation or a retry, choose the [file handoff](#file-handoff). Call `check_media_ready` with `checks` for the work that remains. Include `image` or `speech` when those assets must be generated, `video` or `pdf` for requested renders, and `output` for the destination. Use the same `outputDirectory` you will submit for shared output. For `image_models_missing`, report the setting names in `missingModels`. The speech check verifies the local Edge TTS installation.

If readiness fails, report the failed checks and their error codes. For a preflight-only request, stop here. If the task authorizes local Media setup, continue with the steps below for a managed STDIO server when diagnosis confirms Python or its dependencies are the issue. For a remotely managed backend, report the failure to the host operator.

1. Check which interpreter Media will use, starting with the configured `LOOP_MCP_MEDIA_PYTHON`, then the backend's `.venv` if present, then Python on the server's `PATH`. Confirm the selected interpreter's version and dependencies before treating `backend_start_failed` as a dependency problem.
2. Use an available Python 3.11 or newer supported by the installed Media release. Reuse a healthy dedicated environment or create one with `python -m venv` in a stable user-owned directory outside the downloaded package cache. Run the virtual environment's interpreter with `-m pip install -r` and the `requirements.txt` bundled with the deployed Media release.
3. Set `LOOP_MCP_MEDIA_PYTHON` on the Media MCP server to the absolute path of the dedicated interpreter. Use the server's saved STDIO environment in Loop when it owns the connection. Reconnect the server, then repeat `check_media_ready` with the original checks and output destination. Continue only when the required checks pass. If setup fails, report the remaining error and preserve the approved draft and any completed assets.

An `output_unwritable` result for an explicit `outputDirectory` is diagnosed separately. For shared output, verify the configured artifact root and that the destination is writable within it. Use scratch output only if the requested handoff can deliver scratch files.

## Render jobs

- Give each async submission a unique `idempotencyKey` for this production run, including separate keys for the image, question speech, and answer speech of each question. Keep the keys, submitted inputs, and returned `jobId`s in the session's tool history for resuming. Save the minimal results and IDs by emitting or returning them from Codemode. If the submission timed out or returns `submission_unknown`, reuse the same key and identical inputs to check once the server responds. If the result stays unknown, surface that state before attempting another generation under a new key.
- For a long image or video render, use a single Codemode call with one long Media operation. When the Media tool advertises a wait limit of at least 1,140,000 ms and Loop's Tool timeout is confirmed to be at least 1,200 seconds for that server, pass `waitMs: 1140000` (19 minutes). Start the script with `// @options: {"timeout_ms": 1260000}` (21 minutes). Return the tool result so the session retains its files or job ID. Use the tool's advertised name from discovery.
- If the server or Loop configuration does not support the long wait, use a wait budget within the advertised limit and below Loop's tool timeout. Use `40000` ms with the standard 60-second Loop timeout and a server that accepts it. Omit `waitMs` if the generation tool does not advertise it. The shorter budget is also suitable for speech and routine PDF renders.
- On `succeeded`, use the returned files. If a wait returns `queued` or `running`, call `wait_media_job` with the same `jobId` and the selected budget. Use a separate Codemode call with the long script deadline for each long wait.

For example, after discovering the image tool and confirming the long wait settings:

```javascript
// @options: {"timeout_ms": 1260000}
return await tools["<discovered image tool name>"]({
  prompt: "A red apple on a plain background",
  idempotencyKey: "fixture-quiz-image",
  waitMs: 1140000,
});
```

- With older Media servers that lack `wait_media_job`, use `get_media_job` with a short interval between checks. For `failed`, use `error.code`, `error.stage`, and `error.message` when available. Fix the failed step, reuse available assets, and use a new key for a replacement only after confirmed terminal failure. A successful result with `available: false` needs a saved copy or a replacement for that asset. Use `cancel_media_job` if the user requests cancellation of a known active job. If it returns `cancelling`, use the same wait procedure to confirm the outcome.

## Renderer inputs

Pass one reference per asset. Use Media `imageFileId`, `questionAudioFileId`, and `answerAudioFileId` for scratch files in the same Media instance. For shared files use `imagePath`, `questionAudioPath`, and `answerAudioPath`. For existing files with remote HTTP and no shared filesystem, the renderer also accepts `imageBase64`, `questionAudioBase64`, and `answerAudioBase64` with up to 4 MiB encoded per field and 12 MiB for the whole HTTP request. Prefer file references returned by Media over Base64.

Use `create_vocabulary_quiz_video` for MP4 and `submit_vocabulary_quiz_pdf` for PDF. Supply the same approved text and asset references for both. Omit the optional title. The default card keeps the image visible across the question, three one-second countdown steps, and answer reveal. The PDF lays out the blank and answer cards side by side, one question per page.

### Synthetic smoke example

Check this payload against the async Media quiz schemas. The IDs are fixtures. For a local one-question smoke run without providers, use an existing synthetic PNG and WAV through shared paths. Use a distinct idempotency key for each renderer.

```json
{
  "width": 720,
  "height": 1280,
  "fps": 30,
  "idempotencyKey": "fixture-quiz-video",
  "style": { "watermark": { "text": "Sample Learning" } },
  "questions": [
    {
      "sentenceWithBlank": "This soup tastes ____.",
      "answer": "salty",
      "sentenceWithAnswer": "This soup tastes salty.",
      "supportingTranslation": "这碗汤喝起来很咸。",
      "supportingTranslationAnswer": "咸",
      "phonetic": "/ˈsɔːlti/",
      "questionSpeechText": "This soup tastes",
      "imageFileId": "00000000-0000-4000-8000-000000000001/image.png",
      "imagePresentation": "photo",
      "questionAudioFileId": "00000000-0000-4000-8000-000000000002/speech.mp3",
      "answerAudioFileId": "00000000-0000-4000-8000-000000000003/speech.mp3"
    }
  ]
}
```

For a non-final blank, `She bought ____ at the market yesterday.` uses `What did she buy at the market yesterday?` as its spoken prompt.

## File handoff

Choose a delivery route before submitting a job that produces requested files. If the current session has no way to deliver them, surface the missing capability before rendering. Keep any already-generated `jobId`s and file references for a handoff retry.

- **Shared filesystem:** If Media's shared artifact root is configured via `LOOP_MCP_MEDIA_ARTIFACT_ROOT`, pass an existing authorized workspace directory within that root as `outputDirectory`. Media writes to job subdirectories there. Use the returned shared paths for subsequent quiz calls. Shared files belong to the caller.
- **STDIO scratch:** Use the returned local path. For a final output outside the workspace, copy it into the authorized workspace before registering it in Loop.
- **Remote HTTP with host import:** Use authenticated import only if the current Loop host explicitly exposes a tool that accepts file references bound to the originating MCP connection. Use the advertised schema, and pass the MP4 and PDF together when supported. For media-only output, use the naming rules below if the host can assign names. Otherwise use a route that can save each file under a unique name before registration. Follow the tool's reported registration and cleanup status.
- **Remote HTTP with manual transfer:** With no host import, use a configured shared directory when both hosts can access it, or use an authorized download client if available. Resolve the returned `downloadPath` against the originating Media endpoint and save the files into the workspace. Keep authentication in that client. A download path alone does not establish a delivery route.
- **Local Artifact registration:** In a supported disk-backed Web or Desktop session, call `artifact` with `{ "action": "register", "paths": [...] }` for workspace files. Loop copies them into the session and accepts 1–32 files up to 512 MiB each per call. Register the MP4 and PDF in one batch when both were requested. When the session lacks Artifacts, provide the accessible, saved deliverables directly.
- **Media-only output:** Give each requested asset a unique, descriptive name before registering it. For local delivery, copy them into a fresh workspace delivery folder. Use names such as `q01-image.png`, `q01-question.mp3`, and `q01-answer.mp3`. Keep question order and split more than 32 files across batches. Retain the Media references until the copies are verified.
- **Cleanup and retry:** Release scratch files with `release_media_file` after successful registration or other verified delivery, once no requested render needs them. If the host already released the remote file, use its cleanup status. On failed delivery, retry with the same available result references. Scratch files expire after 24 hours. If cleanup alone fails, keep the delivered artifacts and retry cleanup without registering them again. Report successful registration only when the host confirms it.

See the [Media MCP setup](https://github.com/JimmyDi/loop-mcp#media) for server and backend configuration.
