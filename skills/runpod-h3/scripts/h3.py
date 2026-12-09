"""MiniMax H3 image-to-video on a throwaway RunPod pod. No browser, no sign-in.

  python scripts/h3.py --image start.png --prompt "..." --seconds 15 --out out/clip.mp4

Starts a fresh pod, downloads H3, runs the job through ComfyUI's API, saves the clip,
deletes the pod. The pod is always deleted at the end, also on error or timeout.
Key comes from RUNPOD_API_KEY or scripts/.runpod.env (never printed). Needs an SSH keypair
scripts/id_h3 + id_h3.pub: ssh-keygen -t ed25519 -f scripts/id_h3 -N "" Each pod gets its own random password.
"""
import argparse, json, os, secrets, subprocess, sys, tempfile, time, urllib.request, urllib.error, urllib.parse, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rp

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE = "runpod/comfyui:2.4.1-comfyuiv0.44.0-cuda13.2"
HF = "https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main"
MODELS = [  # (folder, url)
    ("vae", HF + "/vae/minimax_h3_video_vae_int8_convrot.safetensors"),
    ("vae", HF + "/vae/minimax_h3_audio_vae_fp32.safetensors"),
    ("diffusion_models", HF + "/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"),
    ("text_encoders", HF + "/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"),
    ("loras", "https://huggingface.co/lightx2v/Minimax-h3-Turbo/resolve/main/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"),
]
R2V_MODELS = MODELS[:2] + [  # reference mode: different main model, its own 4 step fast lora
    ("diffusion_models", HF + "/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors"),
    MODELS[3],
    ("loras", HF + "/loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors"),
]
PIC_EXT = (".png", ".jpg", ".jpeg", ".webp")
VID_EXT = (".mp4", ".mov", ".webm", ".mkv")
AUD_EXT = (".mp3", ".wav", ".m4a", ".flac", ".ogg")


def kind(f):
    e = os.path.splitext(f)[1].lower()
    return "pic" if e in PIC_EXT else "vid" if e in VID_EXT else "aud" if e in AUD_EXT else None


def prep_media(f, tmp):
    """H3 wants reference video as 24 fps frames, 2-15 s. Returns (path, has_audio)."""
    k = kind(f)
    out = os.path.join(tmp, uuid.uuid4().hex[:8] + (".mp4" if k == "vid" else ".wav"))
    if k == "vid":
        has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", f],
                                        capture_output=True, text=True).stdout.strip())
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", f, "-t", "15", "-r", "24", "-vf", "scale=960:960:force_original_aspect_ratio=decrease:force_divisible_by=2",
               "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"] + (["-c:a", "aac", "-ar", "48000"] if has_audio else ["-an"]) + [out]
    else:
        has_audio = True
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", f, "-t", "30", "-ar", "48000", "-ac", "2", out]
    subprocess.run(cmd, check=True)
    return out, has_audio
ASPECTS = {"9:16": "9:16 (Portrait Widescreen)", "16:9": "16:9 (Widescreen)", "1:1": "1:1 (Square)",
           "3:4": "3:4 (Portrait Standard)", "4:3": "4:3 (Standard)", "2:3": "2:3 (Portrait Photo)", "3:2": "3:2 (Photo)"}
T0 = time.time()


class Abort(BaseException):
    """Give up on this pod (slow machine etc). Not caught by the retry loops; the pod still gets deleted."""


def log(msg):
    print("[%4ds] %s" % (time.time() - T0, msg), flush=True)


def dl_script():
    lines = ["C=/workspace/runpod-slim/ComfyUI; M=$C/models", "while [ ! -d $M ] || [ ! -d $C/input ]; do sleep 3; done", "mkdir -p /dl",
             # progress file the runner can read through ComfyUI's /view (type=input)
             "(while true; do { date; du -sm /dl 2>&1; ls -la /dl 2>&1 | tail -8; tail -5 /dl.err 2>&1; } > $C/input/dl_status.txt; sleep 8; done) &"]
    for folder, url in MODELS:
        name = url.rsplit("/", 1)[1]
        # download beside the target, then rename, so a half file never shows up as a model
        lines.append("(wget -nv -O /dl/%s %s 2>>/dl.err && mv /dl/%s $M/%s/%s || echo FAILED %s >> /dl.err) &" % (name, url, name, folder, name, name))
    lines += ["sleep 1", "echo started >> /dl.err"]
    return chr(10).join(lines) + chr(10)


def create_pod(gpu, cloud, password, disk):
    pub = open(os.path.join(HERE, "id_h3.pub"), encoding="utf-8").read().strip()
    q = """mutation($input: PodFindAndDeployOnDemandInput) {
      podFindAndDeployOnDemand(input: $input) { id costPerHr machine { gpuDisplayName location } } }"""
    inp = {"name": "h3-job-" + time.strftime("%m%d-%H%M"), "imageName": IMAGE, "cloudType": cloud,
           "gpuTypeId": gpu, "gpuCount": 1, "containerDiskInGb": disk, "volumeInGb": 0,
           "ports": "8188/http,22/tcp", "startSsh": True, "supportPublicIp": True,
           "env": [{"key": "COMFYUI_PASSWORD", "value": password}, {"key": "PUBLIC_KEY", "value": pub}]}
    last = None
    for g in [x.strip() for x in gpu.split(",") if x.strip()]:      # first card type that is in stock wins
        for min_dl in (1000, None):                                 # prefer a fast-download machine
            inp["gpuTypeId"] = g
            inp.pop("minDownload", None)
            if min_dl:
                inp["minDownload"] = min_dl
            try:
                return rp.gql(q, {"input": inp})["podFindAndDeployOnDemand"]
            except RuntimeError as e:
                last = e
                if "SUPPLY_CONSTRAINT" not in str(e) and "no longer any instances" not in str(e):
                    raise
    raise RuntimeError("no GPU in stock for: %s (%s)" % (gpu, str(last)[:200]))


def ssh_target(pod_id):
    d = rp.gql("query($i: PodFilter) { pod(input: $i) { runtime { ports { ip isIpPublic privatePort publicPort type } } } }",
               {"i": {"podId": pod_id}})["pod"]
    for p in ((d or {}).get("runtime") or {}).get("ports") or []:
        if p["privatePort"] == 22 and p["isIpPublic"]:
            return p["ip"], p["publicPort"]
    return None


def start_downloads(pod_id, deadline):
    """Push the download script to the pod over SSH and leave it running there."""
    ip, port = wait_for("SSH address", lambda: ssh_target(pod_id), deadline)
    cmd = ["ssh", "-i", os.path.join(HERE, "id_h3"), "-p", str(port), "-o", "StrictHostKeyChecking=no",
           "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
           "root@" + ip, "cat > /dl.sh && (nohup bash /dl.sh > /dl.log 2>&1 &) && echo STARTED"]

    def go():
        r = subprocess.run(cmd, input=dl_script().encode(), capture_output=True, timeout=60)
        if b"STARTED" in r.stdout:
            return True
        raise RuntimeError(r.stderr.decode(errors="replace")[-200:])
    wait_for("SSH login", go, deadline, every=8)


def terminate(pod_id):
    rp.gql("mutation($i: PodTerminateInput!) { podTerminate(input: $i) }", {"i": {"podId": pod_id}})


class Comfy:
    def __init__(self, pod_id, password):
        self.base = "https://%s-8188.proxy.runpod.net" % pod_id
        self.h = {"Authorization": "Bearer " + password, "User-Agent": "Mozilla/5.0 h3-runner"}

    def req(self, path, data=None, headers=None, timeout=60):
        h = dict(self.h); h.update(headers or {})
        r = urllib.request.Request(self.base + path, data=data, headers=h)
        return urllib.request.urlopen(r, timeout=timeout).read()

    def get(self, path):
        return json.loads(self.req(path))

    def post(self, path, obj):
        try:
            return json.loads(self.req(path, json.dumps(obj).encode(), {"Content-Type": "application/json"}))
        except urllib.error.HTTPError as e:   # ComfyUI explains a rejected job in the body
            raise RuntimeError("ComfyUI refused %s: %s" % (path, e.read().decode(errors="replace")[:900]))

    def upload(self, path, name):
        boundary = uuid.uuid4().hex
        body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\n"
                 "Content-Type: application/octet-stream\r\n\r\n" % (boundary, name)).encode()
                + open(path, "rb").read()
                + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n"
                   % (boundary, boundary)).encode())
        return json.loads(self.req("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + boundary}, 120))


def wait_for(what, fn, deadline, every=6):
    last = ""
    while time.time() < deadline:
        try:
            out = fn()
            if out:
                return out
        except Exception as e:  # pod still booting, proxy not ready, etc.
            last = "%s %s" % (type(e).__name__, str(e)[:80])
        time.sleep(every)
    raise TimeoutError("timed out waiting for %s (%s)" % (what, last))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", help="start picture (first frame). Use this OR --ref")
    ap.add_argument("--ref", action="append", default=[], help="reference file, repeatable: up to 9 pictures, 3 videos, 3 sound clips. Prompt calls them <Picture 1>, <Video 1>, <Audio 1>... in the order given per type. Switches to reference mode")
    ap.add_argument("--prompt", required=True, help="describe shot, motion AND sound; call the picture <Picture 1>")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--aspect", default="9:16", choices=sorted(ASPECTS))
    ap.add_argument("--mp", type=float, default=0.6, help="megapixels; 0.6 fits a 24GB card at 15 s")
    ap.add_argument("--seed", type=int, default=4242)
    ap.add_argument("--steps20", action="store_true", help="proper 20 step mode instead of the fast 8 step mode")
    ap.add_argument("--gpu", default="NVIDIA GeForce RTX 4090")
    ap.add_argument("--cloud", default="SECURE", choices=["SECURE", "COMMUNITY", "ALL"])
    ap.add_argument("--disk", type=int, default=80)
    ap.add_argument("--max-minutes", type=float, default=30, help="hard stop: pod is deleted after this long")
    a = ap.parse_args()
    global MODELS
    assert bool(a.image) != bool(a.ref), "give --image (start picture) or --ref (reference pictures), not both"
    for f in a.ref or [a.image]:
        assert os.path.isfile(f), "file not found: " + f
    n = {k: sum(1 for f in a.ref if kind(f) == k) for k in ("pic", "vid", "aud")}
    assert all(kind(f) for f in a.ref), "--ref: unknown file type"
    assert n["pic"] <= 9 and n["vid"] <= 3 and n["aud"] <= 3, "--ref: at most 9 pictures, 3 videos, 3 sound clips"
    if a.ref:
        MODELS = R2V_MODELS

    deadline = T0 + a.max_minutes * 60
    password = secrets.token_urlsafe(24)
    pod = create_pod(a.gpu, a.cloud, password, a.disk)
    pod_id, price = pod["id"], pod["costPerHr"]
    json.dump({"pod_id": pod_id, "pw": password, "started": time.strftime("%Y-%m-%d %H:%M:%S")}, open(os.path.join(HERE, "last_pod.json"), "w"))
    log("pod %s on %s, %.2f USD/hr" % (pod_id, (pod.get("machine") or {}).get("gpuDisplayName"), price))
    ok = False
    try:
        c = Comfy(pod_id, password)
        wait_for("ComfyUI", lambda: c.get("/system_stats"), deadline)
        log("ComfyUI is up")
        start_downloads(pod_id, deadline)
        log("downloads started on the pod")

        seen = {"t": 0, "start": time.time()}

        def models_ready():
            missing = [url.rsplit("/", 1)[1] for folder, url in MODELS
                       if url.rsplit("/", 1)[1] not in c.get("/models/" + folder)]
            if missing and time.time() - seen["t"] > 45:
                seen["t"] = time.time()
                try:
                    st = c.req("/view?filename=dl_status.txt&type=input").decode(errors="replace")
                    log("waiting for %d file(s). pod says: %s" % (len(missing), " | ".join(st.splitlines()[:12])[:700]))
                except Exception as e:
                    log("waiting for %d file(s); no status yet (%s)" % (len(missing), str(e)[:80]))
            if len(missing) == len(MODELS) and time.time() - seen["start"] > 150:
                raise Abort("slow download on this machine: nothing finished after 150 s. Run again for another machine.")
            return not missing
        wait_for("H3 model files", models_ready, deadline, every=10)
        log("models downloaded")

        def put(path, tag):
            name = tag + "_" + uuid.uuid4().hex[:8] + os.path.splitext(path)[1].lower()
            return c.upload(path, name).get("name", name)
        if a.ref:
            try:
                json.dump(c.get("/object_info/MiniMaxH3ReferenceToVideo"), open(os.path.join(HERE, "r2v_object_info.json"), "w"), indent=1)
            except Exception as e:
                log("could not save node info: %s" % str(e)[:80])
            p = json.load(open(os.path.join(HERE, "h3_r2v_api.json"), encoding="utf-8"))
            tmp = tempfile.mkdtemp(prefix="h3ref_")
            cnt = {"pic": 0, "vid": 0, "aud": 0}
            R = p["136"]["inputs"]
            for f in a.ref:
                k = kind(f); i = cnt[k]; cnt[k] += 1; nid = "%s%d" % (k, i)
                if k == "pic":
                    p[nid] = {"class_type": "LoadImage", "inputs": {"image": put(f, nid)}}
                    R["ref_images.ref_image_%d" % i] = [nid, 0]
                elif k == "vid":
                    local, has_audio = prep_media(f, tmp)
                    p[nid] = {"class_type": "LoadVideo", "inputs": {"file": put(local, nid)}}
                    p[nid + "c"] = {"class_type": "GetVideoComponents", "inputs": {"video": [nid, 0]}}
                    R["ref_videos.ref_video_%d" % i] = [nid + "c", 0]
                    if has_audio:
                        R["ref_video_audios.ref_video_audio_%d" % i] = [nid + "c", 1]
                else:
                    local, _ = prep_media(f, tmp)
                    p[nid] = {"class_type": "LoadAudio", "inputs": {"audio": put(local, nid)}}
                    R["ref_audios.ref_audio_%d" % i] = [nid, 0]
            node, secs, fast, noise = "136", "132", "146", "129"
        else:
            p = json.load(open(os.path.join(HERE, "h3_i2v_api.json"), encoding="utf-8"))
            p["114"]["inputs"]["image"] = put(a.image, "start")
            node, secs, fast, noise = "105:104", "105:111", "105:126", "105:15"
        p[node]["inputs"]["prompt"] = a.prompt
        p[secs]["inputs"]["value"] = float(a.seconds)
        p["115"]["inputs"]["aspect_ratio"] = ASPECTS[a.aspect]
        p["115"]["inputs"]["megapixels"] = a.mp
        p[fast]["inputs"]["value"] = not a.steps20
        p[noise]["inputs"]["noise_seed"] = a.seed
        p["92"]["inputs"]["filename_prefix"] = "video/h3job"
        pid = c.post("/prompt", {"prompt": p, "client_id": uuid.uuid4().hex})["prompt_id"]
        t_job = time.time()
        log("job queued")

        def finished():
            h = c.get("/history/" + pid).get(pid)
            if not h:
                return None
            st = h.get("status", {})
            if st.get("status_str") == "error":
                errs = [m[1] for m in st.get("messages", []) if "error" in m[0]]
                raise RuntimeError("ComfyUI job failed: " + json.dumps(errs)[:600])
            return h if st.get("completed") else None

        h = None
        while time.time() < deadline:
            try:
                h = finished()
            except RuntimeError:
                raise
            except Exception:
                h = None
            if h:
                break
            time.sleep(8)
        if not h:
            raise TimeoutError("render did not finish inside --max-minutes")
        render_s = time.time() - t_job
        # node 92 is SaveVideo; reference videos also show up in outputs as previews, so do not take "the first mp4"
        f = [x for x in h["outputs"]["92"].get("images", []) if x["filename"].endswith(".mp4")][0]
        data = c.req("/view?" + urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""), "type": f.get("type", "output")}), timeout=300)
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        open(a.out, "wb").write(data)
        log("saved %s (%.1f MB), render took %ds" % (a.out, len(data) / 1e6, render_s))
        ok = True
    finally:
        try:
            terminate(pod_id)
            log("pod deleted")
        except Exception as e:
            log("!!! COULD NOT DELETE POD %s: %s -- delete it by hand" % (pod_id, str(e)[:200]))
        total = time.time() - T0
        log("total %ds, about %.2f USD" % (total, total / 3600 * price))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
