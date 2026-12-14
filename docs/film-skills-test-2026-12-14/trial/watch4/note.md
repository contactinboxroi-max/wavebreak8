# watch4: watch-video read-back of lifted-nightly.mp4 (control)

Run: `clean.sh watch4 nonet python3 tool/scripts/watch_video.py in.mp4 --no-audio --frames 10 --contact-sheet --workdir out`. Ran fine, 2.4 s, no network use, nothing pip-installed. No elevenlabs hits in the code. No transcription, Jira, URL or highlights path. Output in out/: report.md/html/docx, meta.json, sheet.jpg, 10 frames. My own cuts: mine-1/5/9.png.

What the tool's report says (SEEN, out/report.md and meta.json): 9.8 s, 1080x1920, h264, 10 frames from 0 to 8.8 s, then only image links. No shot list, no description, no words on screen. OCR (--ocr) was not run: tesseract and pytesseract are not installed, and tesseract is a system program, not a PyPI package (SEEN, `which tesseract` empty). The heading says "silent video", yet meta.json probe says AAC audio at -20.4 dB, not silent (SEEN). The label comes only from --no-audio.

What a person sees (SEEN on sheet.jpg, my reading of the frames, not the tool's): caption "She's lifted him every night for two years."; her arms lift the dog onto the bed; the dog climbs four grey steps alone and sits on the bed; buyer photo end card with "A buyer's own photo", "Bed steps for small old dogs", "Link in bio".

The tool only cuts frames. Describing is left to whoever views the images (GUESSED: intended for Claude to look).

RESULT: no read-back: the tool only extracts frames and links them; its report has no shot or text description, and OCR needs a system program that is not present
