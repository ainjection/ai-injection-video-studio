---
name: flow-video-reference
description: Generate in Google Flow using a VIDEO as the ingredient/reference (restyle a clip under 10 s into Lego, 2D cartoon, Pixar style etc.). Drives the Flow web UI by hand (or with the user's own browser automation). Flow video generation spends paid credits.
---

# Google Flow: generate from a video reference

Use when the user wants to generate in Google Flow (flow.google.com) using a video as an ingredient/reference, either one already in the project or a new upload. Source clips must be under 10 s (Flow only makes 10 s).

## Inputs to confirm
- Flow project URL (or use the one open in the browser)
- Which video: name of an existing project video, OR a local file to upload
- The text prompt to send

## Steps
1. Click the + ("Add ingredients") button at the bottom-left of the prompt box.
2. Existing video: select Videos in the left filter, click the video by name (search box if the list is long).
   New upload: Upload media, choose the file, click Agree on the copyright prompt. The upload lands at the top of the Videos list. Wait ~30-40 s until its thumbnail and preview load; it can't be used before then.
3. With the video selected (preview on the right), click Add to prompt. A thumbnail appears above the prompt box.
4. Write the prompt in "What do you want to create?".
5. Send with the arrow button.

A restyle prompt that works: "Restyle this video. Keep exactly the same shot, camera movement, timing, action and
composition as the attached video ... Change only the look into <style>. Same length. No music."

## Notes
- Leave the mode on Agent unless the user says otherwise.
- The copyright agreement only appears for uploads.
- If Add to prompt does nothing after an upload, wait a little longer and reselect the video.
- Remove a wrong ingredient with the x on its thumbnail before sending.
- Sending spends Flow credits (paid), and a video reference can cost more than a plain prompt: show the user the prompt and the credit quote Flow shows, and wait for their go before sending. Test at 720p.
- If you automate these clicks with your own browser tooling, verify the ingredient chip actually attached before sending; Flow's markup changes often.
