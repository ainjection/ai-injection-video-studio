---
name: flow-agent-start-end-video
description: Google Flow Agent mode start + end frame video - attach start image then end image as ingredients and tell the agent "use image 1 as start frame and image 2 as end frame" plus the motion. The preferred route for start/end frame video. Use when the prompt bar is in Agent mode (Start/End slots hidden); otherwise flow-start-end-frame-video.
---

# Google Flow (Agent mode): start + end frame video

Use this when the Flow prompt bar is in Agent mode (the Start/End slots are hidden). If the bar shows Start / End slots instead, use flow-start-end-frame-video.

## Inputs to confirm
- Flow project (URL, or the one already open)
- Start frame image name (image 1)
- End frame image name (image 2)
- Optional extra motion prompt (e.g. "she ollies off the finger into the cup")

If an image name is missing, list the project's images and ask which to use.

## Steps
Use the user's preferred browser (read the built-in-browser or chrome-browser skill first). The user must already be signed in to Flow.
1. Open the Flow project. Confirm the All media gallery loads.
2. In the prompt bar, turn on Agent (the Agent chip turns white/active).
3. Click + (bottom-left of the prompt bar) to open the asset picker ("ingredients").
4. Find the start image (Search assets or scroll), check the preview, click Add to prompt. It appears as the first thumbnail above the text box.
5. Click + again, find the end image, check the preview, click Add to prompt. It becomes the second thumbnail.
6. In "What do you want to create?" type: `use image 1 as start frame and image 2 as end frame` and append any motion description the user gave.
7. Click the → send button. The agent builds the video; wait for it to appear in the gallery.

## Checks
- Order matters: the first image added is image 1 (start). Confirm the thumbnails are in the right order before sending (the × on each removes it).
- Picker names are truncated — verify each pick via the preview.
- Sending uses Flow credits. Before any paid generation, send the user the prompt and the cost and wait for an explicit go.
- Report which frames and prompt were used once the video is ready.

## Tips
- Images must already be in the project; otherwise use Upload media in the picker.

## Automating it
If you drive Flow with your own browser automation, run one job per shot: Agent mode on,
video, 16:9, x1, 720p; attach the start image then the end image (attach order = image
order); prompt `use image 1 as start frame and image 2 as end frame. <motion>`. Log and
check that Agent is on, both ingredients attached (2/2), the prompt was sent and the file
downloaded.
- Omni 1.2 Flash: Flow quoted about 60 credits a clip. If your automation has a credit cap,
  raise it only after the user approves the cost, and state the clip length in the prompt.
- Agent mode takes 2 items in total.
- After an agent job Flow can be left with no composer; reset to the generate screen before the next job.
