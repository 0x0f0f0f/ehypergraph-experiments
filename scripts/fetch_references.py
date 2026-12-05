#!/usr/bin/env python3
"""Fetch the third-party material that references/ points to but does not redistribute.

    python3 scripts/fetch_references.py                     # repos and papers
    python3 scripts/fetch_references.py --repos             # only repository clones
    python3 scripts/fetch_references.py --papers            # only arXiv PDFs + sources
    python3 scripts/fetch_references.py --only rewalt egg   # restrict to these names
    python3 scripts/fetch_references.py --dry-run           # print actions, change nothing

Repositories: every table in references/repos.toml is cloned into
references/repos/<name>/ and checked out (detached) at its pinned `commit`.
Papers: every references/papers/<slug>/arxiv-id.txt gets `paper.pdf` (the arXiv PDF)
and `src/` (the unpacked arXiv source, when the authors uploaded one).

Idempotent: existing clones at the pinned commit, existing paper.pdf files and
existing src/ directories are skipped; a clone at a different commit is reported
and left alone. Everything fetched here is gitignored. Standard library only.
"""
from __future__ import annotations

import argparse
import gzip
import io
import pathlib
import shutil
import subprocess
import sys
import tarfile
import time
import tomllib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
REFS = ROOT / "references"
USER_AGENT = "e-hyp-engine-fetch-references/1.0 (reference library bootstrap)"
ARXIV_DELAY_S = 3.0  # arXiv asks automated clients for at most one request every 3 seconds


def log(msg: str) -> None:
    print(msg, flush=True)


def git(*args: str, cwd: pathlib.Path | None = None) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def fetch_repo(name: str, spec: dict, dry_run: bool) -> None:
    dest = REFS / "repos" / name
    url, commit = spec["url"], spec["commit"]
    if dest.exists():
        if not (dest / ".git").exists():
            log(f"skip  repos/{name}: exists and is not a git checkout")
            return
        head = git("rev-parse", "HEAD", cwd=dest)
        if head == commit:
            log(f"ok    repos/{name} @ {commit[:12]}")
        else:
            log(f"skip  repos/{name}: at {head[:12]}, pin is {commit[:12]} (remove the directory to re-fetch)")
        return
    log(f"clone repos/{name} <- {url} @ {commit[:12]}")
    if dry_run:
        return
    tmp = dest.with_name(f".{name}.partial")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        git("init", "--quiet", cwd=tmp)
        git("remote", "add", "origin", url, cwd=tmp)
        git("fetch", "--quiet", "--depth", "1", "origin", commit, cwd=tmp)
        git("checkout", "--quiet", "--detach", "FETCH_HEAD", cwd=tmp)
    except subprocess.CalledProcessError as err:
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(f"fetch_references: git failed for {name}: {err.stderr.strip()}")
    tmp.rename(dest)


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def unpack_source(blob: bytes, dest: pathlib.Path, arxiv_id: str) -> str:
    """Unpack an arXiv e-print (tar.gz, single gzipped .tex, or PDF-only) into dest."""
    if blob.startswith(b"%PDF"):
        return "no source (PDF-only submission)"
    tmp = dest.with_name(".src.partial")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as tar:
            tar.extractall(tmp, filter="data")
    except tarfile.ReadError:
        data = gzip.decompress(blob) if blob[:2] == b"\x1f\x8b" else blob
        (tmp / f"{arxiv_id.replace('/', '_')}.tex").write_bytes(data)
    tmp.rename(dest)
    return "unpacked"


def fetch_paper(slug: str, arxiv_id: str, dry_run: bool, last_request: list[float]) -> None:
    pdir = REFS / "papers" / slug
    jobs = []
    if not (pdir / "paper.pdf").exists():
        jobs.append(("pdf", f"https://arxiv.org/pdf/{arxiv_id}"))
    if not (pdir / "src").exists():
        jobs.append(("src", f"https://arxiv.org/e-print/{arxiv_id}"))
    if not jobs:
        log(f"ok    papers/{slug}")
        return
    for kind, url in jobs:
        target = "paper.pdf" if kind == "pdf" else "src/"
        log(f"get   papers/{slug}/{target} <- {url}")
        if dry_run:
            continue
        wait = ARXIV_DELAY_S - (time.monotonic() - last_request[0])
        if wait > 0:
            time.sleep(wait)
        try:
            blob = http_get(url)
        except OSError as err:
            log(f"warn  papers/{slug}: {url} failed ({err}); continuing")
            continue
        finally:
            last_request[0] = time.monotonic()
        if kind == "pdf":
            (pdir / "paper.pdf").write_bytes(blob)
        else:
            log(f"      papers/{slug}/src: {unpack_source(blob, pdir / 'src', arxiv_id)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repos", action="store_true", help="clone the repositories in references/repos.toml")
    ap.add_argument("--papers", action="store_true", help="download arXiv PDFs and sources")
    ap.add_argument("--only", nargs="+", metavar="NAME", help="repo names / paper slugs to fetch")
    ap.add_argument("--dry-run", action="store_true", help="print what would be fetched")
    args = ap.parse_args()
    do_repos = args.repos or not args.papers
    do_papers = args.papers or not args.repos
    only = set(args.only or [])
    matched: set[str] = set()

    if do_repos:
        repos = tomllib.loads((REFS / "repos.toml").read_text(encoding="utf-8"))
        for name in sorted(repos):
            if only and name not in only:
                continue
            matched.add(name)
            fetch_repo(name, repos[name], args.dry_run)

    if do_papers:
        last_request = [0.0]
        for id_file in sorted((REFS / "papers").glob("*/arxiv-id.txt")):
            slug = id_file.parent.name
            if only and slug not in only:
                continue
            matched.add(slug)
            fetch_paper(slug, id_file.read_text(encoding="utf-8").strip(), args.dry_run, last_request)

    if unknown := only - matched:
        sys.exit(f"fetch_references: no repo or arXiv paper named {sorted(unknown)}")


if __name__ == "__main__":
    main()
