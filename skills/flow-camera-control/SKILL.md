---
name: flow-camera-control
description: Control the CAMERA of an AI video in Google Flow (Omni 1.2 Flash) with a grey "pill" guide clip plus a character reference picture. Proven on orbit and crane-up moves with a vehicle character. Use when the user asks for a specific camera move (orbit, crane, push in, follow, reveal), "camera control", "use the grey clip", "pill clip", or a video made from a video reference plus a character sheet. Written so any model runs it the same way.
---

# Flow camera control (grey guide clip + character picture)

A reference video carries the camera AND whatever is in it. So the subject is replaced by a
striped block (people: a striped capsule). The model copies the camera and has nothing else to
copy. The look comes from one character picture and the words.

The pill-clip idea and the ready-made move library come from Sirio Berati's
[ai-filmmaking-camera-control-seedance-2-5](https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5)
(MIT licence). This skill adapts it to Google Flow.

Keep a proven result per move (the clip plus a `compare-grey-vs-result.png`) to compare
new runs against.

## Rules that always apply
- Never press send without an explicit go from the user. Before any paid generation, send the
  user the prompt, the move and the cost and wait. If the Agent setting "Confirm before
  generating" is on Never, the arrow spends at once.
- Price: Flow shows no quote in Agent mode. Observed: about 60 credits for one 7 s 720p
  Omni 1.2 Flash clip with a video reference. Tell the user it is an estimate.
- Running it by hand or through your own browser automation are both fine; say which you used.
- For a recurring character, keep a locked look and identity text block and paste it, never
  retype it.
- No emojis in prompts or replies.

## Step 1 - get the grey guide clip (under 10 s, 7 s is proven)
Two sources:
1. Ready-made: clone the repo above; `templates/<ID>/pill.mp4` (137 moves, picture index in
   `templates/INDEX.md`). These are built around PEOPLE (capsules). Good for presenters and
   characters on foot. Each folder also has `prompts/video.txt` to borrow camera wording from.
2. Build your own (vehicles, products, anything not person-shaped) with the repo's three.js
   engine: a scene with the striped block, grey ground and grey stand-in blocks, plus a camera
   path set by a few constants: distance `R`, start and end angle `A0`/`A1` (0 = dead ahead
   of the subject's front, 90 = square on its right flank), camera height `H0`/`H1`, and
   duration `DUR`. Render the frames headless (Puppeteer or similar) to `frames/`, then:
   ```
   ffmpeg -y -framerate 24 -i frames/f%04d.png -c:v libx264 -crf 16 -movflags +faststart -profile:v high -level:v 4.1 -pix_fmt yuv420p pill-<move>.mp4
   ffmpeg -y -i pill-<move>.mp4 -vf "fps=6/7,scale=640:-2,tile=3x2" -frames:v 1 sheet-pill.png
   ```
   LOOK at sheet-pill.png before going on. If the subject has a side that must never be
   seen, keep the camera on the other side.

## Step 2 - the character picture: ONE picture only
Flow accepts two image chips then silently refuses a third (seen repeatedly).
Join the views into one sheet:
```
ffmpeg -y -i front.jpg -i side.jpg -i rear.jpg -filter_complex "[0]scale=-2:900[a];[1]scale=-2:900[b];[2]scale=-2:900[c];[a][b][c]hstack=3" -q:v 2 sheet.jpg
```
So the job is always 2 ingredients: one picture + one grey clip.

## Step 3 - the prompt
Keep one proven prompt file per character and change only THE SHOT block.
Shape:
1. A short distinct first sentence (Flow names the tile from it).
2. "The attached VIDEO is a coarse blockout reference. It provides only the camera position,
   the camera movement, the timing and the spatial relationships. Do not use its blockout
   appearance, materials, colours or scene."
3. One line per stand-in: striped block = the subject (and which end is its front), grey
   ground = what, grey blocks = what. "No striped block, no stripes and no white circle ever
   appear in the final video."
4. "The attached PICTURE shows <subject> three times ... It is ONE <subject> shown from three
   views, so only ONE appears in the video. Take only the <subject>, never its background."
5. The locked LOOK and identity text, unchanged.
6. THE SHOT: one continuous shot, same length as the attached video; where the camera starts,
   how it moves, where it ends, in plain words; "Keep the camera path, the camera height, the
   speed and the timing from the attached video exactly."
7. AUDIO: ambience only, no speech, no narration, no music. No readable text.
Wording that fixed real faults: "eyes LARGE and round, as big as in the attached picture";
"NO yellow lines anywhere"; "no number plate of any kind, not even a blank one".
Not fixed by words yet: colours drifting slightly dusty; vehicles parked too tight against buildings.
Do not use @Image / @Video tokens in Flow. Say "the attached video", "the attached picture".

## Step 4 - run it in Flow by hand (claude-in-chrome, your own new tab)
1. `tabs_context_mcp`, `tabs_create_mcp`, open the Flow project. Never use or close the user's own tabs.
2. Click the + at the bottom left of the prompt box. Pick the picture row, click "Add to prompt".
3. Upload the grey clip from disk without opening the OS file dialog:
   run this JS first, then click "Upload media", then `find` the file input and `file_upload`
   the mp4 onto its ref.
   ```js
   const oc=HTMLInputElement.prototype.click;
   HTMLInputElement.prototype.click=function(){ if(this.type==='file'){ if(!this.isConnected){document.body.appendChild(this);} return; } return oc.call(this); };
   ```
4. Wait about 30 s until the clip's row shows a thumbnail. Select it, "Add to prompt".
   The prompt box must show 2 chips.
5. Paste the prompt. Do NOT type it (Enter sends). Use a paste event:
   ```js
   const ed=document.querySelector('flow-rich-text-editor .ProseMirror, [contenteditable="true"]');
   ed.focus(); const dt=new DataTransfer(); dt.setData('text/plain',T);
   ed.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));
   ```
   Check `ed.innerText.length` equals the prompt length.
6. Open the sliders icon to read model / aspect / count (expect Omni 1.2 Flash, 16:9, x1).
   Leave with the back arrow, do not press Save. You cannot rely on changing the model; the user picks it.
7. STOP. Screenshot, show the user the prompt + move + estimated price. Wait for an explicit go.
8. On the go: click the arrow once. About 2 to 6 minutes.
9. Download: click the new tile, download icon top right, "720p Original size" (not the
   upscales). It lands in your browser's Downloads folder; move it to your project folder.

Batch alternative: if you have your own browser automation for Flow, submit an Agent-mode
job with the two ingredients in order [sheet.jpg, pill.mp4]. If Flow's agent asks
Approve / Always approve, it will sit there until someone clicks.

## Step 5 - check before saying it worked
```
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames:format=duration -of csv=p=0 result.mp4
ffmpeg -y -i result.mp4 -vf "fps=6/7,scale=640:-2,tile=3x2" -frames:v 1 sheet-result.png
ffmpeg -y -i sheet-pill.png -i sheet-result.png -filter_complex vstack compare-grey-vs-result.png
```
Read compare-grey-vs-result.png and check, frame by frame: camera matches the grey clip;
no stripes / grey blocks / white circle; one subject only; identity holds (correct details,
hidden sides unseen, no text, no plate); list every fault plainly.
Show the user the clip + the comparison sheet.

## Not known yet
- Whether Omni 1.2 accepts a reference clip longer than 10 s (old limit was under 10 s).
- Whether output can run 11 to 15 s with a video reference.
- How well it holds with people (capsule clips) rather than a vehicle.
- Seedance 2.5 on Higgsfield with the same clips: prepared, never run.
