# CoderAnimeMe Video Production Skill

## Purpose

This is the reusable workflow for **every CoderAnimeMe video**. Keep the workflow in this single `skill.md` file; do not create separate per-video workflow documents.

## Standard workflow

1. **Plan first.** Decide the video concept, source code, rendered output, and thumbnail style.
2. **Create the runnable source.** For a CSS-only demo, create a self-contained HTML file with inline CSS and the required HTML markup so the animation can run in a browser. Keep the source needed for CodeType Studio.
3. **Run the demo — user.** Open the HTML file in a browser and run the animation.
4. **Add the output — user.** After running the demo, add the rendered output footage or screenshots to the video project.
5. **Record the typing footage — user.** Use CodeType Studio to record the source code in the required aspect ratio.
6. **Check the video — assistant.** Inspect the video’s duration, resolution, audio, and key frames.
7. **Create the voiceover — assistant.** Generate or adjust the AI voiceover to match the final video length and keep it clear and natural.
8. **Edit and add the voiceover — assistant.** Add the voiceover to the video, synchronize it with the visuals, and ensure the ending is not cut off.
9. **Extract frame screenshots — assistant.** Take screenshots of key frames from the final edited video.
10. **Create the thumbnail — assistant.** Use a suitable frame screenshot and the selected thumbnail style to create the final thumbnail.
11. **Publish — user and assistant.** The user uploads the finished video to YouTube; the assistant updates the video metadata with the YouTube URL, final duration, and thumbnail.

## Roles

- **User:** plan decisions, run the demo, add rendered output, record footage, and upload to YouTube.
- **Assistant:** create or adjust source files, check the video, create and edit the voiceover, extract frames, create thumbnails, and update metadata.

## Tool

- CodeType Studio live app: https://pabitra27706-oss.github.io/Code-writer/
- Provide direct raw-file download links when sharing code files.
