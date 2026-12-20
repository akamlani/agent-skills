# Input Sources

## URL
- Fetch the page and extract the job body only (title, responsibilities, requirements, preferred, benefits can be dropped).
- Common ATS hosts: Lever, Greenhouse, Ashby, Workable, Workday. Workable and some Workday pages render client-side; fall back as described in SKILL.md.

## Image or screenshot
- Read the image directly and transcribe the posting text verbatim into a temporary text file before running the script.
- If text is partly cut off or blurry, say which lines are unreadable rather than guessing.

## Video
Video cannot be read directly. Use one of:
1. **Transcript first**: if the video has captions or a transcript, use that as pasted text.
2. **Frames**: if `ffmpeg` is installed, sample one frame every few seconds and read the frames containing slide or screen text:
   ```
   ffmpeg -i <video> -vf "fps=1/5" <outdir>/frame_%03d.png
   ```
   Put `<outdir>` in an empty directory. Treat the frames as images per the section above.
3. **No transcript and no ffmpeg**: ask the user for the transcript or a screenshot of the on-screen text.

Spoken content in a video is only captured if it is transcribed; say so when the keyword list is based on frames alone.
