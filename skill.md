# CoderAnimeMe Video Production Skill

## Purpose

This is the reusable workflow for **every CoderAnimeMe video**. Keep the workflow in this single `skill.md` file; do not create separate per-video workflow documents.

## Roles and file exchange

- **Assistant:** plan the video, create a new Google Drive folder, save a copy of the code there, check and edit recordings, create the voiceover, add framing/effects, extract frames, create the thumbnail, prepare the video name and description, and update Git/metadata.
- **User:** download the code from Drive, run the demo, make the screen recording and code-writing recording, upload those recordings back to the same Drive folder, and upload the finished video to YouTube.
- Use the video’s Drive folder for recordings and file exchange. Keep large recorded videos out of Git unless they are specifically required.
- Provide direct raw-file download links when sharing code files.

## Standard workflow

1. **Plan and decide.** Decide the video concept, title, source code, rendered output, aspect ratio, and thumbnail style.
2. **Create the Drive folder — assistant.** Create a new Google Drive folder for the video with a clear name such as `CoderAnimeMe - Video-XXX`.
3. **Save a code copy — assistant.** Upload a copy of the source code to that Drive folder. For a CSS-only demo, include a self-contained HTML file with inline CSS and the required HTML markup so the animation can run in a browser. Keep the source needed for CodeType Studio.
4. **Download and record — user.** Download the code from Drive, run the HTML demo, and make the screen recording and code-writing/CodeType Studio recording.
5. **Upload recordings — user.** Upload the screen recording, code-writing recording, and any other required assets back to the same Drive folder.
6. **Inspect and merge — assistant.** Download and inspect the recordings. Check duration, resolution, audio, and key frames. Merge the typing and rendered-output clips, crop or frame them correctly, and keep the final video at the intended aspect ratio.
7. **Create the voiceover — assistant.** Generate or adjust the AI voiceover to match the final video length. Keep it clear, natural, and synchronized with the visuals.
8. **Edit and add voice/framing — assistant.** Add the voiceover to the merged video, apply the required framing or visual adjustments, and ensure the ending is not cut off.
9. **Extract frames and create thumbnail — assistant.** Extract key-frame screenshots from the finished video and create the final thumbnail using the selected style.
10. **Prepare video name and description — assistant.** Prepare the title, description, tags, and other metadata for approval.
11. **Update Git and metadata — assistant.** Add the required source files and metadata, update the video JSON and index, and commit/push only to the current branch. Do not commit large recordings unless required.
12. **Publish — user and assistant.** The user uploads the finished video to YouTube and provides the URL. The assistant updates the YouTube URL and final video metadata.

## Per-video checklist

- [ ] Video concept and title decided
- [ ] New Drive folder created
- [ ] Code copy uploaded to Drive
- [ ] User downloaded code and made recordings
- [ ] User uploaded recordings to Drive
- [ ] Recordings inspected and merged
- [ ] Voiceover matched to video length and added
- [ ] Framing/visual edits completed
- [ ] Frame screenshots extracted
- [ ] Thumbnail created
- [ ] Video name and description prepared
- [ ] Git and metadata updated
- [ ] YouTube upload completed and URL added

## Tool

- CodeType Studio live app: https://pabitra27706-oss.github.io/Code-writer/
