#!/usr/bin/env python3
"""A/B benchmark of two llama-server endpoints: throughput and AIME25 accuracy.

Stdlib only. Throughput figures come from the `timings` object of each chat
completion response (the 2026-08-21 method in ../../README.md).

  bench.py throughput --url URL --profile qwen38|qwen4 --corpus FILE --out FILE
  bench.py aime       --url URL --profile qwen38|qwen4 --data aime25.json --out FILE.jsonl
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request

# Per-model request settings: each model's recommended sampler, and the body
# fields that turn thinking off or select the thinking level under test.
PROFILES = {
    "qwen38": {
        "sampler": {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0},
        "no_think": {"chat_template_kwargs": {"enable_thinking": False}},
        "think": {},
    },
    "qwen4": {
        "sampler": {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0},
        "no_think": {"reasoning_effort": "off"},
        "think": {},  # template default (high); --effort overrides
    },
}
# The same Qwen4 request settings serve the Magnitude engine (--stream timing).
PROFILES["magnitude"] = PROFILES["qwen4"]

PROSE = "Write an essay of about 500 words on the history of the transistor."
CODE = ("Write a Python module that implements an LRU cache class with get, put "
        "and delete methods, O(1) operations, type hints, docstrings, and a "
        "unittest suite covering eviction order and capacity edge cases.")


def chat(url, body, timeout=7200):
    req = urllib.request.Request(
        url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.load(r)
    out["_wall_s"] = round(time.time() - t0, 2)
    return out


def chat_stream(url, body, timeout=7200):
    """Streamed completion timed at the client, for servers without `timings`.

    Prompt rate is prompt tokens over time to the first streamed delta; decode
    rate is completion tokens over the time from that delta to the end.
    """
    body = {**body, "stream": True, "stream_options": {"include_usage": True}}
    req = urllib.request.Request(
        url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    first = None
    content, reasoning, usage, finish, timings = [], [], {}, None, {}
    with urllib.request.urlopen(req, timeout=timeout) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            ev = json.loads(line[5:])
            usage = ev.get("usage") or usage
            timings = ev.get("timings") or timings
            for ch in ev.get("choices") or []:
                d = ch.get("delta") or {}
                piece = d.get("content") or ""
                think = d.get("reasoning_content") or d.get("reasoning") or ""
                if (piece or think) and first is None:
                    first = time.time()
                content.append(piece)
                reasoning.append(think)
                finish = ch.get("finish_reason") or finish
    t1 = time.time()
    first = first or t1
    pn, cn = usage.get("prompt_tokens"), usage.get("completion_tokens")
    client = {
        "prompt_n": pn,
        "prompt_per_second": pn / (first - t0) if pn and first > t0 else None,
        "predicted_n": cn,
        "predicted_per_second": cn / (t1 - first) if cn and t1 > first else None,
        "ttft_s": round(first - t0, 3),
    }
    return {"choices": [{"finish_reason": finish, "message": {
                "content": "".join(content), "reasoning_content": "".join(reasoning)}}],
            "usage": usage, "timings": {**client, **timings},
            "_client_timings": client, "_wall_s": round(t1 - t0, 2)}


def vram():
    q = subprocess.run(
        ["nvidia-smi", "--query-gpu=memory.used,memory.total",
         "--format=csv,noheader,nounits"], capture_output=True, text=True)
    used, total = (int(x) for x in q.stdout.strip().split(","))
    return {"used_mib": used, "free_mib": total - used}


def timing_row(label, rep, resp):
    t = resp.get("timings", {})
    msg = resp["choices"][0]["message"]
    row = {
        "probe": label, "rep": rep,
        "prompt_n": t.get("prompt_n"),
        "prompt_per_second": t.get("prompt_per_second"),
        "predicted_n": t.get("predicted_n"),
        "predicted_per_second": t.get("predicted_per_second"),
        "draft_n": t.get("draft_n"),
        "draft_n_accepted": t.get("draft_n_accepted"),
        "wall_s": resp["_wall_s"],
        "client_timings": resp.get("_client_timings"),
        "finish": resp["choices"][0].get("finish_reason"),
        "content_chars": len(msg.get("content") or ""),
        "reasoning_chars": len(msg.get("reasoning_content") or ""),
    }
    print(json.dumps(row), flush=True)
    return row


def cmd_throughput(a):
    p = PROFILES[a.profile]
    chat = chat_stream if a.stream else globals()["chat"]
    model = a.model or a.profile
    corpus = open(a.corpus, encoding="utf-8").read()
    rows = []
    base = {"model": model, "cache_prompt": False, **p["sampler"], **p["no_think"]}
    # Prompt processing: a long document, then a one-token-class answer.
    for chars in a.pp_chars:
        doc = (corpus * (chars // len(corpus) + 1))[:chars]
        for rep in range(a.reps):
            # A unique first line defeats any prefix reuse between repetitions.
            body = {**base, "max_tokens": 16, "messages": [{
                "role": "user",
                "content": f"Run {rep}-{time.time_ns()}.\n\n{doc}\n\nReply with the single word: done"}]}
            rows.append(timing_row(f"pp_{chars}_chars", rep, chat(a.url, body)))
    for label, prompt, n in (("tg_prose", PROSE, 700), ("tg_code", CODE, 900)):
        for rep in range(a.reps):
            body = {**base, "max_tokens": n,
                    "messages": [{"role": "user", "content": prompt}]}
            rows.append(timing_row(label, rep, chat(a.url, body)))
    # Generation with thinking on, as most callers use the endpoint.
    think = {"model": model, "cache_prompt": False, **p["sampler"], **p["think"]}
    for rep in range(a.reps):
        body = {**think, "max_tokens": 1500,
                "messages": [{"role": "user", "content": CODE}]}
        rows.append(timing_row("tg_code_thinking", rep, chat(a.url, body)))
    result = {"profile": a.profile, "url": a.url, "vram_after": vram(), "rows": rows}
    json.dump(result, open(a.out, "w"), indent=1)


def extract_answer(text):
    """Last \\boxed{...} integer, else the last standalone integer."""
    boxed = re.findall(r"\\boxed\{\s*([^{}]*?)\s*\}", text or "")
    cand = boxed[-1] if boxed else None
    if cand is None:
        nums = re.findall(r"(?<![\d.])\d{1,3}(?![\d.])", text or "")
        cand = nums[-1] if nums else None
    if cand is None:
        return None
    digits = re.sub(r"[^\d]", "", cand)
    return int(digits) if digits else None


def cmd_aime(a):
    p = PROFILES[a.profile]
    rows = [r["row"] for r in json.load(open(a.data))["rows"]]
    done = set()
    try:
        for line in open(a.out):
            d = json.loads(line)
            done.add((d["id"], d["sample"]))
    except FileNotFoundError:
        pass
    extra = dict(p["think"])
    if a.effort:
        extra["reasoning_effort"] = a.effort
    with open(a.out, "a") as f:
        for sample in range(a.samples):
            for r in rows:
                if (r["id"], sample) in done:
                    continue
                body = {"model": a.model or a.profile, "cache_prompt": False,
                        "max_tokens": a.max_tokens, **p["sampler"], **extra,
                        "messages": [{"role": "user", "content":
                            r["problem"] + "\n\nSolve the problem. The answer is an "
                            "integer from 0 to 999. End with the final answer as "
                            "\\boxed{N}."}]}
                try:
                    resp = chat(a.url, body)
                    msg = resp["choices"][0]["message"]
                    got = extract_answer(msg.get("content"))
                    t = resp.get("timings", {})
                    rec = {"id": r["id"], "sample": sample,
                           "expected": int(r["answer"]), "got": got,
                           "correct": got == int(r["answer"]),
                           "finish": resp["choices"][0].get("finish_reason"),
                           "completion_tokens": resp.get("usage", {}).get("completion_tokens"),
                           "predicted_per_second": t.get("predicted_per_second"),
                           "draft_n": t.get("draft_n"),
                           "draft_n_accepted": t.get("draft_n_accepted"),
                           "wall_s": resp["_wall_s"],
                           "content_tail": (msg.get("content") or "")[-300:]}
                except Exception as e:  # recorded as a failed item, never retried silently
                    rec = {"id": r["id"], "sample": sample, "expected": int(r["answer"]),
                           "got": None, "correct": False, "error": repr(e)}
                f.write(json.dumps(rec) + "\n")
                f.flush()
                print(json.dumps({k: rec.get(k) for k in
                                  ("id", "sample", "correct", "got", "expected",
                                   "finish", "completion_tokens", "wall_s", "error")}),
                      flush=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("throughput")
    t.add_argument("--corpus", required=True)
    t.add_argument("--pp-chars", type=int, nargs="+", default=[100000, 360000])
    t.add_argument("--reps", type=int, default=3)
    t.add_argument("--stream", action="store_true",
                   help="time a streamed response at the client")
    t.set_defaults(fn=cmd_throughput)
    q = sub.add_parser("aime")
    q.add_argument("--data", required=True)
    q.add_argument("--samples", type=int, default=1)
    q.add_argument("--max-tokens", type=int, default=65536)
    q.add_argument("--effort", default=None)
    q.set_defaults(fn=cmd_aime)
    for s in (t, q):
        s.add_argument("--url", required=True)
        s.add_argument("--profile", required=True, choices=sorted(PROFILES))
        s.add_argument("--out", required=True)
        s.add_argument("--model", default=None, help="request model id (default: profile name)")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
