---
name: runpod-h3
description: Make a MiniMax H3 image-to-video clip with sound (talking, acting, up to 15 s) on a throwaway RunPod GPU, no browser and no sign-in. Use for "make an H3 clip", "H3 video of X", "run it on RunPod", cheap video with voice for ads and shorts. About 5 cents for 5 s, 11 cents for 15 s.
---

# RunPod H3

One command starts a fresh pod, downloads H3, renders, saves the clip locally, deletes the pod.

The runner scripts (`h3.py`, `rp.py`) and the ComfyUI job recipes (`h3_i2v_api.json`, `h3_r2v_api.json`) are bundled in this skill's `scripts/` folder. Set `RUNPOD_API_KEY` in your environment and create the SSH keypair once with `ssh-keygen -t ed25519 -f scripts/id_h3 -N ""`.

```
python scripts/h3.py --image <start.png> --seconds 15 --aspect 9:16 --out <project>-media/<name>.mp4 --prompt "<prompt>"
```

Run it in the background and wait on the log line `pod deleted` / exit code. Options: `--seed N`,
`--mp 0.6` (size, 0.6 = 608x1056; that is the most a 24GB card takes at 15 s), `--steps20` (proper
20 step mode, slower, untested on 24GB), `--gpu "NVIDIA L40S"` for a 48GB card (about 1.09/hr) when going
bigger, `--max-minutes 30` (hard stop, pod is deleted whatever happens).

## Rules
- Stills first: make or pick the start picture, show the user, then render.
- Spending: before any paid generation, send the user the prompt and the cost and wait for an explicit go.
  Report the actual cost after each run.
- Prompt: call the picture `<Picture 1>`, describe the shot, the motion AND the sound. Dialogue goes in
  quotes with the accent ("says warmly in a soft English accent: \"...\""). One continuous shot works best.
- H3 output has stereo sound. An agent cannot hear it: transcribe speech with faster-whisper to check the words,
  measure loudness, and tell the user the voice and music are theirs to judge.
- Licence: check the H3 licence for your country before anything made with it is published (see Licence below).
- After every run check `python scripts/rp.py` shows no pod left running.

## How it works (for fixing it)
- `rp.py`: GraphQL helper, API key read from the `RUNPOD_API_KEY` environment variable (or `scripts/.runpod.env`) (never print it). If `rest.runpod.io` does not resolve on your network, use GraphQL.
- `h3.py`: `podFindAndDeployOnDemand` with image `runpod/comfyui:2.4.1-comfyuiv0.44.0-cuda13.2`, its own random
  `COMFYUI_PASSWORD` (12+ chars or ComfyUI will not start) and `PUBLIC_KEY` from `scripts/id_h3.pub`.
- The image ignores dockerArgs, so the model download is pushed over SSH (public IP + port from the pod's
  runtime ports). Files land in `/dl` then are moved into `ComfyUI/models/...` so a half file is never listed.
- ComfyUI is driven through `https://<pod>-8188.proxy.runpod.net` with `Authorization: Bearer <password>`:
  `/models/<folder>`, `/upload/image`, `/prompt`, `/history/<id>`, `/view`.
- The job recipe is `h3_i2v_api.json`. It came from the `prompt` tag inside a clip ComfyUI saved
  (`ffprobe -show_entries format_tags`): any ComfyUI mp4 carries its own API recipe, use that to add workflows.
- Timings on a 4090, fast 8 step mode, 0.6MP: 5 s clip 81-110 s render, 15 s clip 443 s. Pod up to
  models-ready is about 95 s. Whole 5 s job 209 s, 0.05 USD.
- The official Runpod plugin (`mcp__plugin_runpod_runpod__*`) is handy for looking at pods, balance and billing.
- 48GB test: `--gpu "NVIDIA L40S" --mp 1.0 --steps20 --seconds 15` gave 768x1376, render 2255 s (37.5 min), 0.72 USD. About 7x the fast-mode price.
- Some machines download at 2 MB/s. The script asks for minDownload 1000 and aborts if no model file has finished after 150 s (abort path not yet seen working); just run again.
- A small network volume (about 10GB) is useful for keeping ComfyUI files between runs.
- Fast mode at mp 1.0, 15 s, on an RTX 6000 Ada (L40S was out of stock): render 1135 s, 0.41 USD total = 27 cents per 10 s. Full quality (`--steps20`) works out at about 48 cents per 10 s.
- Price ladder for a 15 s clip: 4090 mp 0.6 fast 0.11 / 48GB mp 1.0 fast 0.41 / 48GB mp 1.0 --steps20 0.72. Sensible default: 4090 mp 0.6 fast.
- `--gpu` takes a comma list and uses the first type in stock, e.g. `--gpu "NVIDIA L40S,NVIDIA RTX 6000 Ada Generation,NVIDIA L40,NVIDIA RTX A6000,NVIDIA A40"`. RTX 5090 (32GB) at mp 1.0 is untested.
- Reference mode (proven): `--ref pic1.png --ref pic2.png` (up to 9 pictures, no `--image`) uses `h3_r2v_api.json`, model `minimax_h3_ref2va_pruned_int8_convrot` + 4 step lora `minimax_h3_ref2v_turbo_4step_v0.1`. Prompt names them `<Picture 1>`, `<Picture 2>` and describes a NEW scene. 10 s, mp 0.6, 4090: render 123 s, whole job 223 s, 0.06 USD. Identity and outfit held. Node inputs for reference media can be read from the pod's `/object_info` (ref_videos.ref_video_N, ref_video_audios.ref_video_audio_N, ref_audios.ref_audio_N).
- Reference videos and sound clips (proven): `--ref clip.mp4 --ref voice.mp3` (3 videos, 3 sounds max; prompt tags `<Video 1>`, `<Audio 1>`). Videos are re-encoded locally to 24 fps, 15 s max, then LoadVideo -> GetVideoComponents; audio via LoadAudio. Output is read from node 92 only (reference videos also appear in outputs as previews).
- Optional: a tiny local web UI (stdlib `server.py` + `index.html`) can queue jobs one at a time through h3.py, keep a `jobs.json` list and offer a Stop button that kills h3.py and deletes the pod.
- Pod start time varies a lot (26 s to 265 s before ComfyUI is up), so a 5 s clip has cost 0.05 to 0.15 USD. Not built yet: keeping one pod alive across several queued jobs, which would remove that overhead.

## Licence
- Check comfy.org/minimax/license before publishing. At the time of writing the H3 Community License excluded the US, EU, UK and South Korea, so self-hosted H3 (RunPod counts) in those regions needs a commercial licence from platform.minimax.io/h3-license.
- Comfy Cloud subscriptions state that they include commercial rights to what you generate. So in an excluded region, treat RunPod H3 output as tests and internal only, and make anything to be published on Comfy Cloud (or under your own commercial licence). Check current Comfy Cloud plan prices and credit rates on comfy.org/pricing.

## Comfy Cloud route
- Comfy Cloud plugin (`mcp__plugin_comfy-cloud_comfy-cloud__*`, OAuth): run_template `video_minimax_h3_r2v` with input_overrides, upload_file for pictures, wait_for_job, get_output. Generating needs a paid subscription.
- Browser fallback at cloud.comfy.org: in the page, `await app.loadGraphData(await (await fetch('https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/templates/video_minimax_h3_r2v.json')).json())`, upload pictures on each LoadImage's hidden file input, set widgets through `app.graph.getNodeById(id).widgets`, click Run. 10 s, mp 1.0 (768x1376), 4 step fast: about 2.5 min start to finish. Get the clip out with fetch(video.currentSrc) -> blob -> a[download] click. `/api/history` is not available there (history_v2 needs an X-Comfy-Client header).
