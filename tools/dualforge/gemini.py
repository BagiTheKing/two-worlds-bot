"""Gemini client for DualForge: structured answers, video and image input, key and model rotation, a cache and a ledger.

Keys come from GEMINI_API_KEY, GEMINI_API_KEY_2, ... (quota is per Google Cloud project, so each key adds its own
allowance). A key is never printed. Uploaded files belong to the key that uploaded them, so a request with media is
retried with another key only after uploading there too.
"""
import base64
import hashlib
import json
import mimetypes
import os
import re
import time

import requests

API = "https://generativelanguage.googleapis.com"
SKIP = ("tts", "embedding", "image", "imagen", "veo", "audio", "live", "robotics", "computer-use", "aqa", "gemma",
        "learnlm", "nano-banana", "deep-research", "lyria", "omni", "customtools")


class GeminiError(RuntimeError):
    pass


def keys():
    ks = [os.environ.get("GEMINI_API_KEY")] + [os.environ.get(f"GEMINI_API_KEY_{i}") for i in range(2, 10)]
    seen = []
    for k in ks:
        if k and k not in seen:
            seen.append(k)
    return seen


def scrub(text):
    """Never let a key reach a log, a reply or a commit."""
    for k in keys():
        text = text.replace(k, "[key]")
    return text


def version(name):
    m = re.search(r"gemini-(\d+)(?:\.(\d+))?", name)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)


class Gemini:
    def __init__(self, out_dir, cache_dir=None, log=print):
        self.keys = keys()
        if not self.keys:
            raise GeminiError("no GEMINI_API_KEY in the environment")
        self.out, self.log = out_dir, log
        self.cache = cache_dir or os.path.join(out_dir, "cache")
        os.makedirs(self.cache, exist_ok=True)
        self.ledger = []
        self.spent = set()                   # (key index, model) out of its daily quota, or not offered to this key
        self.files = {}                      # (key index, sha) -> file uri
        self._models = None

    # ---- models
    def models(self):
        if self._models is None:
            errs = []
            for key in self.keys:
                r = requests.get(f"{API}/v1beta/models", params={"pageSize": 1000}, headers={"x-goog-api-key": key}, timeout=60)
                if r.ok:
                    self._models = [m["name"].split("/")[-1] for m in r.json().get("models", [])
                                    if "generateContent" in m.get("supportedGenerationMethods", [])]
                    break
                errs.append(f"HTTP {r.status_code}")
            else:
                raise GeminiError("models could not be listed: " + ", ".join(errs))
        return self._models

    def ranked(self, tier):
        """tier: 'deep' (pro first, then flash) or 'fast' (flash first, then lite). Newest version first."""
        names = [n for n in self.models() if n.startswith("gemini-") and not any(s in n for s in SKIP)]
        names = [n for n in names if not re.search(r"-(\d{3}|\d{2}-\d{4}|\d{2}-\d{2})$", n)] or names

        def kind(n):
            return "lite" if "lite" in n else "pro" if "pro" in n else "flash"
        order = {"deep": ("pro", "flash", "lite"), "fast": ("flash", "lite", "pro")}[tier]
        names.sort(key=lambda n: (order.index(kind(n)), tuple(-v for v in version(n)), "latest" in n, n))
        pin = os.environ.get(f"DUALFORGE_{tier.upper()}_MODEL")
        return ([pin] if pin else []) + [n for n in names if n != pin]

    # ---- media
    @staticmethod
    def sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        return h.hexdigest()

    def upload(self, ki, path):
        """The Files API (resumable); returns the uri once the file is ACTIVE."""
        sha = self.sha(path)
        if (ki, sha) in self.files:
            return self.files[(ki, sha)]
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        size = os.path.getsize(path)
        h = {"x-goog-api-key": self.keys[ki]}
        r = requests.post(f"{API}/upload/v1beta/files", timeout=120, json={"file": {"display_name": os.path.basename(path)}},
                          headers={**h, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                                   "X-Goog-Upload-Header-Content-Length": str(size),
                                   "X-Goog-Upload-Header-Content-Type": mime})
        r.raise_for_status()
        with open(path, "rb") as f:
            r = requests.post(r.headers["X-Goog-Upload-URL"], data=f, timeout=600, headers={
                "Content-Length": str(size), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
        r.raise_for_status()
        info = r.json()["file"]
        for _ in range(60):
            if info.get("state") == "ACTIVE":
                self.files[(ki, sha)] = info["uri"]
                return info["uri"]
            if info.get("state") == "FAILED":
                raise GeminiError(f"{os.path.basename(path)}: the upload could not be processed")
            time.sleep(3)
            info = requests.get(f"{API}/v1beta/{info['name']}", headers=h, timeout=60).json()
        raise GeminiError(f"{os.path.basename(path)}: still processing after 3 minutes")

    def _part(self, ki, p):
        """Text, {'image': path}, {'video': path, 'fps': 4, 'start': 1.0, 'end': 6.0}."""
        if isinstance(p, str):
            return {"text": p}
        if "image" in p:
            with open(p["image"], "rb") as f:
                data = base64.b64encode(f.read()).decode()
            return {"inlineData": {"mimeType": mimetypes.guess_type(p["image"])[0] or "image/jpeg", "data": data}}
        part = {"fileData": {"mimeType": "video/mp4", "fileUri": self.upload(ki, p["video"])}}
        meta = {}
        if p.get("fps"):
            meta["fps"] = p["fps"]
        if p.get("start") is not None:
            meta["startOffset"] = f"{p['start']:.2f}s"
        if p.get("end") is not None:
            meta["endOffset"] = f"{p['end']:.2f}s"
        if meta:
            part["videoMetadata"] = meta
        return part

    def _key_of(self, parts, system, schema, tier, temperature):
        sig = [p if isinstance(p, str) else {**p, **{k: self.sha(p[k]) for k in ("image", "video") if k in p}} for p in parts]
        return hashlib.sha256(json.dumps([sig, system, schema, tier, temperature], sort_keys=True).encode()).hexdigest()[:24]

    # ---- the request
    def ask(self, parts, schema=None, system=None, tier="deep", temperature=0.2, label="ask", max_tokens=32768, fresh=False):
        """One answer: parsed JSON with a schema, text without. The same request twice costs nothing (cache)."""
        ck = os.path.join(self.cache, self._key_of(parts, system, schema, tier, temperature) + ".json")
        if os.path.exists(ck) and not fresh:
            with open(ck) as f:
                hit = json.load(f)
            self.ledger.append({"label": label, "model": hit["model"], "cached": True})
            return hit["answer"]
        cfg = {"temperature": temperature, "maxOutputTokens": max_tokens}
        if schema:
            cfg.update({"responseMimeType": "application/json", "responseSchema": schema})
        errors = []
        for model in self.ranked(tier):
            for ki in range(len(self.keys)):
                if (ki, model) in self.spent:
                    continue
                for attempt in range(4):
                    t0 = time.time()
                    try:
                        body = {"contents": [{"role": "user", "parts": [self._part(ki, p) for p in parts]}],
                                "generationConfig": cfg}
                        if system:
                            body["systemInstruction"] = {"parts": [{"text": system}]}
                        r = requests.post(f"{API}/v1beta/models/{model}:generateContent", json=body, timeout=600,
                                          headers={"x-goog-api-key": self.keys[ki]})
                    except requests.RequestException as e:
                        errors.append(f"{model} key {ki + 1}: {type(e).__name__}")
                        time.sleep(5 * (attempt + 1))
                        continue
                    if r.status_code == 200:
                        got = self._read(r.json(), schema)
                        if got is None:                      # cut off or blocked: once more, then the next model
                            errors.append(f"{model}: unusable reply ({self._why(r.json())})")
                            if attempt:
                                break
                            continue
                        u = r.json().get("usageMetadata", {})
                        self.ledger.append({"label": label, "model": model, "key": ki + 1, "seconds": round(time.time() - t0, 1),
                                            "in": u.get("promptTokenCount", 0), "out": u.get("candidatesTokenCount", 0),
                                            "thinking": u.get("thoughtsTokenCount", 0)})
                        self.log(f"[gemini] {label}: {model} key {ki + 1}, {u.get('promptTokenCount', 0)} in / "
                                 f"{u.get('candidatesTokenCount', 0)} out, {time.time() - t0:.0f}s")
                        with open(ck, "w") as f:
                            json.dump({"model": model, "answer": got}, f)
                        return got
                    txt = scrub(r.text)
                    if r.status_code == 429 and ("PerDay" in txt or "limit: 0" in txt):
                        self.spent.add((ki, model))
                        errors.append(f"{model} key {ki + 1}: no quota left today")
                        break
                    if r.status_code in (429, 500, 502, 503, 504):
                        m = re.search(r'"retryDelay":\s*"(\d+)', txt)
                        wait = min(65, int(m.group(1)) + 2 if m else 12 * (attempt + 1))
                        errors.append(f"{model} key {ki + 1}: HTTP {r.status_code}")
                        self.log(f"[gemini] {label}: {model} key {ki + 1} HTTP {r.status_code}, waiting {wait}s")
                        time.sleep(wait)
                        continue
                    errors.append(f"{model} key {ki + 1}: HTTP {r.status_code} {txt[:300]}")
                    if r.status_code in (403, 404):
                        self.spent.add((ki, model))
                    break
        raise GeminiError(f"{label}: every model and key failed:\n  " + "\n  ".join(errors[-12:]))

    @staticmethod
    def _why(js):
        c = (js.get("candidates") or [{}])[0]
        return c.get("finishReason") or js.get("promptFeedback", {}).get("blockReason") or "empty"

    @staticmethod
    def _read(js, schema):
        c = (js.get("candidates") or [{}])[0]
        txt = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
        if not txt.strip():
            return None
        if not schema:
            return txt
        try:
            return json.loads(txt)
        except json.JSONDecodeError:
            return None

    def save_ledger(self):
        tot = {}
        for e in self.ledger:
            if e.get("cached"):
                continue
            t = tot.setdefault(e["model"], {"calls": 0, "in": 0, "out": 0, "thinking": 0})
            t["calls"] += 1
            for k in ("in", "out", "thinking"):
                t[k] += e[k]
        with open(os.path.join(self.out, "ledger.json"), "w") as f:      # (no model names in a published file)
            json.dump([{k: v for k, v in e.items() if k != "model"} for e in self.ledger], f, indent=1)
        return tot
