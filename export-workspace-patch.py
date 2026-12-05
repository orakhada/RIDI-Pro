#!/usr/bin/env python3
"""Export all dirty repos in the E70Q10 Android workspace into a cumulative git patch."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile

DEFAULT_SOURCE_TREE = "/home/orakhada/ridi-workspace/android-sources/nxp-o8.0.0_1.0.0-ga"
DEFAULT_OUTPUT = (
    "/home/orakhada/ridi-manifest/patches/"
    "0011-feat-e70q10-add-os-level-auto-full-refresh-counter-a.patch"
)
MAX_UNTRACKED_BYTES = 2 * 1024 * 1024
SKIP_SUFFIXES = (".pyc", ".o", ".ko", ".tmp")
SKIP_REL_PATHS = ("webview/SystemWebView.apk",)

PATCH_HEADER = (
    b"From: orakhada <orakhada@users.noreply.github.com>\n"
    b"Subject: [PATCH 0011] feat(e70q10): cumulative RIDI Paper Pro Android 8.0 customizations\n\n"
)


def is_dirty_repo(source_tree: Path, rel: str) -> tuple[str, bool]:
    repo_dir = source_tree / rel
    if not (repo_dir / ".git").exists():
        return (rel, False)
    res = subprocess.run(
        ["git", "-C", str(repo_dir), "status", "--porcelain"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return (rel, res.returncode == 0 and bool(res.stdout.strip()))


def should_skip_untracked(repo_dir: Path, rel: str, sub: str) -> str | None:
    full_rel = f"{rel}/{sub}".replace("\\", "/")
    if any(full_rel.endswith(p) for p in SKIP_REL_PATHS):
        return "excluded large prebuilt binary"
    if sub.endswith(SKIP_SUFFIXES):
        return "ignored build/cache artifact suffix"
    path = repo_dir / sub
    if path.is_symlink():
        return None
    if not path.is_file():
        return "not a regular file"
    size = path.stat().st_size
    if size > MAX_UNTRACKED_BYTES:
        return f"exceeds {MAX_UNTRACKED_BYTES} bytes ({size} bytes)"
    return None


def rewrite_untracked_diff(raw: bytes, rel: str, sub: str) -> bytes:
    rel_sub = f"{rel}/{sub}".encode("utf-8")
    lines = raw.splitlines(keepends=True)
    out: list[bytes] = []
    in_header = True
    for line in lines:
        if in_header:
            if line.startswith(b"diff --git "):
                line = b"diff --git a/" + rel_sub + b" b/" + rel_sub + b"\n"
            elif line.startswith(b"+++ "):
                line = b"+++ b/" + rel_sub + b"\n"
            elif line.startswith((b"@@", b"GIT binary patch")):
                in_header = False
        out.append(line)
    return b"".join(out)


def export_repo(source_tree: Path, rel: str) -> bytes:
    repo_dir = source_tree / rel
    chunks: list[bytes] = []

    tracked = subprocess.run(
        [
            "git",
            "-C",
            str(repo_dir),
            "diff",
            "--binary",
            "HEAD",
            f"--src-prefix=a/{rel}/",
            f"--dst-prefix=b/{rel}/",
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    if tracked:
        if not tracked.endswith(b"\n"):
            tracked += b"\n"
        chunks.append(tracked)

    untracked_raw = subprocess.run(
        ["git", "-C", str(repo_dir), "ls-files", "--others", "--exclude-standard", "-z"],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    untracked_files = sorted(
        p.decode("utf-8") for p in untracked_raw.split(b"\x00") if p
    )
    for sub in untracked_files:
        reason = should_skip_untracked(repo_dir, rel, sub)
        if reason is not None:
            print(f"[skip] {rel}/{sub}: {reason}", file=sys.stderr)
            continue
        res = subprocess.run(
            ["git", "-C", str(repo_dir), "diff", "--no-index", "--binary", "--", "/dev/null", sub],
            stdout=subprocess.PIPE,
        )
        if res.returncode not in (0, 1):
            raise subprocess.CalledProcessError(res.returncode, res.args)
        if res.stdout:
            fixed = rewrite_untracked_diff(res.stdout, rel, sub)
            if not fixed.endswith(b"\n"):
                fixed += b"\n"
            chunks.append(fixed)

    return b"".join(chunks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-tree", default=DEFAULT_SOURCE_TREE)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    source_tree = Path(args.source_tree)
    project_list = source_tree / ".repo" / "project.list"
    if not project_list.is_file():
        print(f"Missing repo project list: {project_list}", file=sys.stderr)
        return 1

    projects = [line.strip() for line in project_list.read_text(encoding="utf-8").splitlines() if line.strip()]
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda r: is_dirty_repo(source_tree, r), projects))

    dirty_repos = sorted(rel for rel, dirty in results if dirty)
    payload_parts = [PATCH_HEADER]
    for rel in dirty_repos:
        part = export_repo(source_tree, rel)
        if part:
            payload_parts.append(part)

    payload = b"".join(payload_parts)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".patch-", dir=str(output_path.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
        os.chmod(tmp_name, 0o664)
        os.replace(tmp_name, output_path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise

    diff_count = sum(1 for line in payload.splitlines() if line.startswith(b"diff --git "))
    size_kb = len(payload) / 1024.0
    print(
        f"Exported {len(dirty_repos)} dirty repos ({diff_count} files, {size_kb:.1f} KB) -> {output_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
