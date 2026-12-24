"""A 'video' job: Google's video model makes one short clip for each beat, as inspiration for the Blender build.

A clip: {id, title, prompt, refs: [{from: "preview:<branch>" or a path in the repo, t: seconds, crop: [x0, y0, x1, y1] (0..1)}]}.
The model is found by asking Google what each key can use (its name is never written down here or in the reply). A key
without billing for videos says so in the report."""
import base64
import concurrent.futures as cf
import os
import re
import subprocess
import time

import requests

import media
from gemini import API, scrub


def still(ref, folder, k):
    src = media.fetch(ref["from"], folder)
    dst = os.path.join(folder, f"ref_{k}.jpg")
    x0, y0, x1, y1 = ref.get("crop", [0, 0, 1, 1])
    vf = f"crop=iw*{x1 - x0:.4f}:ih*{y1 - y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},scale=1024:-2"
    media.sh(media.FF, "-v", "error", "-y", "-ss", str(ref.get("t", 0)), "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "2", dst)
    return dst


def call(key, method, url, body=None, raw=False):
    if not url.startswith("https://"):
        url = API + url
    if not url.startswith(API + "/"):
        raise RuntimeError("that address is not Google's API")               # the key goes nowhere else
    r = requests.request(method, url, json=body, headers={"x-goog-api-key": key}, timeout=1200)
    if not r.ok:
        raise RuntimeError(f"HTTP {r.status_code}: {scrub(r.text)[:500]}")
    return r.content if raw else r.json()


def doors(key):
    """[(how, model)], the best first: what this key can make videos with."""
    out = []
    for m in call(key, "GET", "/v1beta/models?pageSize=1000").get("models", []):
        n = m["name"].split("/")[-1]
        words = f"{m.get('displayName', '')} {m.get('description', '')}"
        if "veo" in n and "predictLongRunning" in m.get("supportedGenerationMethods", []):
            out.append(("long", n))
        elif re.search(r"omni", n) or re.search(r"generat\w* (?:and edit\w* )?videos?|video generation", words, re.I):
            out.append(("talk", n))
    out.sort(key=lambda d: (d[0] == "long", "lite" in d[1], [-int(x) for x in re.findall(r"\d+", d[1])[:2]], d[1]))
    return out


def by_talk(key, model, c, refs, job):
    body = {"model": model, "input": [{"type": "text", "text": c["prompt"]}] + [
        {"type": "image", "mime_type": "image/jpeg", "data": base64.b64encode(open(f, "rb").read()).decode()} for f in refs],
        "response_format": {"type": "video", "aspect_ratio": "16:9", "duration": f"{job.get('seconds', 8)}s", "resolution": job.get("quality", "720p")}}
    if refs:
        body["generation_config"] = {"video_config": {"task": "reference_to_video"}}
    r = call(key, "POST", "/v1beta/interactions", body)
    for _ in range(180):
        if r.get("status") not in ("in_progress", "queued"):
            break
        time.sleep(6)
        r = call(key, "GET", "/v1beta/interactions/" + r["id"])
    parts = [p for s in (r.get("steps") or []) + (r.get("outputs") or []) for p in (s.get("content") or [s]) if isinstance(p, dict)]
    v = [p for p in parts if p.get("type") == "video" and (p.get("data") or p.get("uri"))]
    if not v:
        raise RuntimeError("no video came back: " + (" ".join(p.get("text", "") for p in parts)[:400] or str(r.get("status"))))
    if v[-1].get("data"):
        return base64.b64decode(v[-1]["data"])
    f = re.search(r"files/[\w-]+", v[-1]["uri"])
    if not f:
        return call(key, "GET", v[-1]["uri"], raw=True)
    for _ in range(60):
        if call(key, "GET", "/v1beta/" + f[0]).get("state") != "PROCESSING":
            break
        time.sleep(3)
    return call(key, "GET", f"/v1beta/{f[0]}:download?alt=media", raw=True)


def by_long(key, model, c, refs, job):
    def img(f):
        return {"bytesBase64Encoded": base64.b64encode(open(f, "rb").read()).decode(), "mimeType": "image/jpeg"}
    par = {"aspectRatio": "16:9", "durationSeconds": 8, "resolution": job.get("quality", "720p")}
    try:
        r = call(key, "POST", f"/v1beta/models/{model}:predictLongRunning", {"instances": [{"prompt": c["prompt"], "referenceImages": [
            {"image": img(f), "referenceType": "asset"} for f in refs[:3]]}], "parameters": par})
    except RuntimeError as e:
        if "HTTP 400" not in str(e):
            raise
        r = call(key, "POST", f"/v1beta/models/{model}:predictLongRunning", {"instances": [{"prompt": c["prompt"]}], "parameters": par})
    for _ in range(120):
        if r.get("done"):
            break
        time.sleep(8)
        r = call(key, "GET", "/v1beta/" + r["name"])
    uri = re.search(r'"uri": "([^"]+)"', __import__("json").dumps(r))
    if not uri:
        raise RuntimeError("no video came back: " + scrub(str(r.get("error") or r.get("response")))[:400])
    return call(key, "GET", uri[1], raw=True)


def make(g, c, job, folder, out):
    refs = [still(x, folder, f"{c['id']}_{i}") for i, x in enumerate(c.get("refs", []))]
    why = []
    for ki, key in enumerate(g.keys):
        for how, model in g.doors.get(ki, []):
            if (ki, model) in g.shut:
                continue
            t0 = time.time()
            for go in range(2):
                try:
                    data = (by_talk if how == "talk" else by_long)(key, model, c, refs, job)
                    dst = os.path.join(out, c["id"] + ".mp4")
                    with open(dst, "wb") as f:
                        f.write(data)
                    subprocess.run([media.FF, "-v", "error", "-y", "-i", dst, "-vf", "fps=2,scale=480:-2,tile=4x4", "-frames:v", "1",
                                    os.path.join(out, c["id"] + ".jpg")], check=True)
                    return {"id": c["id"], "ok": True, "key": ki + 1, "door": how, "seconds": round(time.time() - t0)}
                except Exception as e:
                    s = scrub(f"{type(e).__name__}: {e}")
                    why.append(f"key {ki + 1}, {how}: {s[:420]}")
                    print(c["id"], why[-1], flush=True)
                    if re.search(r"HTTP (401|403|404|429)", s):
                        g.shut.add((ki, model))
                        break
                    if "HTTP 4" in s:
                        break
                    time.sleep(10)
    return {"id": c["id"], "ok": False, "why": why[-8:]}


def run(g, job, out):
    folder = os.path.join(out, "media")
    os.makedirs(folder, exist_ok=True)
    g.doors, g.shut, L = {}, set(), [f"# {job['title']}", ""]
    for ki, key in enumerate(g.keys):
        try:
            g.doors[ki] = doors(key)
        except Exception as e:
            L.append(f"- key {ki + 1}: {scrub(str(e))[:200]}")
        print("key", ki + 1, g.doors.get(ki), flush=True)
    L += [f"- key {ki + 1}: {len(d)} ways to make videos" for ki, d in g.doors.items()]
    done = [make(g, job["clips"][0], job, folder, out)]                      # the first alone: if no key can, stop there
    if done[0]["ok"]:
        with cf.ThreadPoolExecutor(2) as ex:
            done += list(ex.map(lambda c: make(g, c, job, folder, out), job["clips"][1:]))
    L += ["", "## Clips", ""]
    for c in job["clips"]:
        d = next((x for x in done if x["id"] == c["id"]), None)
        L.append(f"- **{c['id']}** {c['title']}: " + ("not tried" if d is None else f"made in {d['seconds']} s" if d["ok"] else "failed: " + " | ".join(d["why"])))
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    if not any(d["ok"] for d in done):
        raise RuntimeError("no clip was made; see report.md")
    return {"clips": done}
