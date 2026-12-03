"""Parallel ranged downloader for public Hugging Face model repos.

This server stalls any single connection after ~10 MB, but many short connections each get ~55 KB/s, so a file
is fetched as many small byte ranges in parallel (a new connection per range) and checked against the SHA-256
that the Hub publishes for LFS files. Files go to <out>/<repo name>/. No token is sent (public repos only).
Usage: python pdl.py <repo id> [--include GLOB ...] [--exclude GLOB ...] [--out DIR] [--workers N]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, fnmatch, hashlib, os, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("repo")
ap.add_argument("--include", nargs="*", default=None)
ap.add_argument("--exclude", nargs="*", default=[])
ap.add_argument("--out", default="/workspace/hf_cache/models")
ap.add_argument("--workers", type=int, default=128)
ap.add_argument("--piece-mb", type=float, default=2)
ap.add_argument("--revision", default="main")
args = ap.parse_args()

from huggingface_hub import HfApi

info = HfApi().model_info(args.repo, files_metadata=True, revision=args.revision, token=False)
rev = info.sha
files = []
for s in info.siblings:
    name = s.rfilename
    if args.include is not None and not any(fnmatch.fnmatch(name, p) for p in args.include):
        continue
    if any(fnmatch.fnmatch(name, p) for p in args.exclude):
        continue
    files.append((name, s.size or 0, s.lfs.sha256 if s.lfs else None))
dest = Path(args.out) / args.repo.split("/")[-1]
dest.mkdir(parents=True, exist_ok=True)
total = sum(f[1] for f in files)
print(f"{args.repo}@{rev[:10]}: {len(files)} files, {total / 2**30:.2f} GB -> {dest}", flush=True)
(dest / ".source").write_text(f"{args.repo}@{rev}\n")

PIECE = int(args.piece_mb * 2**20)
done_bytes = 0
lock = threading.Lock()
t0 = time.time()


def url(name):
    return f"https://huggingface.co/{args.repo}/resolve/{rev}/{name}"


def fetch_range(name, path, start, end):
    """Download bytes [start, end] into path at offset start; a new connection each try."""
    global done_bytes
    for attempt in range(30):
        try:
            req = urllib.request.Request(url(name), headers={"Range": f"bytes={start}-{end}",
                                                             "User-Agent": "hw4-pdl/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if len(data) != end - start + 1:
                raise IOError(f"short read {len(data)}")
            fd = os.open(path, os.O_WRONLY)
            try:
                os.pwrite(fd, data, start)
            finally:
                os.close(fd)
            with lock:
                done_bytes += len(data)
            return
        except Exception as e:  # retry with a fresh connection
            time.sleep(min(30, 2 + attempt * 2))
    raise RuntimeError(f"{name} bytes {start}-{end}: gave up")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(2**24), b""):
            h.update(block)
    return h.hexdigest()


def reporter(stop):
    while not stop.wait(60):
        el = time.time() - t0
        rate = done_bytes / max(el, 1)
        left = (total - done_bytes) / max(rate, 1)
        print(f"  {done_bytes / 2**30:.2f}/{total / 2**30:.2f} GB  {rate / 2**20:.2f} MB/s  "
              f"elapsed {el / 60:.0f} min, ~{left / 60:.0f} min left", flush=True)


stop = threading.Event()
threading.Thread(target=reporter, args=(stop,), daemon=True).start()
with ThreadPoolExecutor(max_workers=args.workers) as pool:
    for name, size, sha in sorted(files, key=lambda f: f[1]):
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.stat().st_size == size and (sha is None or sha256(path) == sha):
            with lock:
                done_bytes += size
            print(f"have {name}", flush=True)
            continue
        part = path.with_name(path.name + ".part")
        with open(part, "wb") as f:
            f.truncate(size)
        if size == 0:
            part.replace(path); continue
        jobs = [pool.submit(fetch_range, name, part, s, min(s + PIECE, size) - 1) for s in range(0, size, PIECE)]
        for j in as_completed(jobs):
            j.result()
        if sha is not None and sha256(part) != sha:
            raise SystemExit(f"SHA-256 mismatch for {name}")
        part.replace(path)
        print(f"got {name} ({size / 2**20:.1f} MB){' sha256 ok' if sha else ''}", flush=True)
stop.set()
print(f"DONE {args.repo} in {(time.time() - t0) / 60:.1f} min, {done_bytes / 2**30:.2f} GB", flush=True)
