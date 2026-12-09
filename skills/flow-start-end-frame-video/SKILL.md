---
name: flow-start-end-frame-video
description: Generate a video in Google Flow from a chosen start frame and end frame image plus a text prompt, using images already in a Flow project. Drives the Flow web UI by hand (or with the user's own browser automation). Flow video generation spends paid credits.
---

# Google Flow: start + end frame video

Makes a video in Google Flow (flow.google.com) that animates from one project image (start frame) to another (end frame), guided by a prompt.

## Inputs to confirm with the user
- Flow project (URL, or the one already open)
- Start frame image name (e.g. HERO-start-fingertip.jpg)
- End frame image name (e.g. HERO-end-cup-handle.jpg)
- Prompt describing the motion between the two frames
- Optional: settings (default seen: Video · 720p · 10s · x1)

If any image name is missing, list the project's images and ask which to use.

## Steps
Use the user's browser (a browser-automation skill or MCP if they have one, otherwise give them the clicks). The user must already be signed in to Flow.

1. Open the Flow project URL. Confirm the image gallery (All media) loads.
2. In the prompt bar at the bottom, click Start. The "Select a frame image" picker opens on the project's Images.
3. Type the start image name in Search assets (or scroll the list), select it, check the preview, then click Add to prompt. The Start slot now shows a thumbnail.
4. Click End, find and select the end image the same way, then Add to prompt.
5. Click the What do you want to create? box and enter the prompt.
6. Check the settings chip (e.g. Video · 720p · 10s · x1); change it only if the user asked.
7. Click the → (generate) button. Wait for the new video to appear at the top of the gallery.

## Checks
- Before generating, confirm both Start and End thumbnails are the intended images (the picker list names are truncated, so verify via the preview).
- Generating spends Flow credits (paid): show the user the prompt and the credit cost and wait for their go before clicking generate. Test at 720p.
- A forced end frame can make the clip morph towards it near the end: check the result at play speed.
- If the frames picker is missing or fails on the current Flow model, use the agent route below.
- Report back when the video is ready and which frames/prompt were used.

## Tips
- Images need to be in the project already; if not, use Upload media in the picker.
- The ⇄ button between Start and End swaps the two frames.

## Alternative: agent route
The Flow Agent can often do it more simply: attach the start image and the end image as ingredients, and ask the agent to make the video from the prompt, naming which image is the start and which is the end ("use image 1 as the start frame and image 2 as the end frame. ...").
