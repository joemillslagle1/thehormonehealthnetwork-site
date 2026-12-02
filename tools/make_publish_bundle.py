#!/usr/bin/env python3
"""Package everything that changed since the last published commit into one tar.gz for a cloud agent to commit.

The box has no git push credentials and no inline tool can commit files, so publishing = hand a bundle to a
Cursor cloud agent (CloudAgent launch with files: [file://...]) which extracts it into the repo, commits and opens
a PR; then merge the PR with cursor-github merge_pull_request and run `sync` here.

    python3 tools/make_publish_bundle.py            # fetch origin, list changes, write the bundle
    python3 tools/make_publish_bundle.py --list     # list only
    python3 tools/make_publish_bundle.py sync       # AFTER the PR is merged: move the local base to origin/main

Output: /workspace/hhn-site-publish/publish_YYYYMMDD_HHMM.tar.gz (contains MANIFEST.txt and DELETE.txt).
Limit for a CloudAgent launch is 46 MB of attachments; the script refuses to go over 40 MB.
"""
import datetime as dt, os, subprocess, sys, tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(ROOT), "hhn-site-publish")


def git(*a, check=True):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=check).stdout


def changes():
    out = git("status", "--porcelain=v1", "-z", "--untracked-files=all")
    items = out.split("\0")
    res, i = [], 0
    while i < len(items):
        e = items[i]; i += 1
        if len(e) < 4:
            continue
        st, path = e[:2].strip(), e[3:]
        if st.startswith("R"):
            i += 1
        res.append((st, path))
    return res


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    git("fetch", "-q", "origin")
    head, remote = git("rev-parse", "HEAD").strip(), git("rev-parse", "origin/main").strip()
    if mode == "sync":
        git("reset", "-q", "--mixed", "origin/main")
        left = changes()
        print(f"Local base moved to origin/main {remote[:8]}. Files still different from the repo: {len(left)}")
        for st, p in left[:30]:
            print(" ", st, p)
        return
    if head != remote:
        print(f"WARNING: origin/main ({remote[:8]}) is ahead of the local base ({head[:8]}). "
              f"Someone/something committed to the repo outside this pipeline:")
        print(git("log", "--oneline", f"{head}..{remote}"))
        print("Review with: git diff --stat HEAD origin/main ; then run `sync` only if those changes are expected.")
    ch = changes()
    if not ch:
        print("Nothing to publish: the working tree matches the repo.")
        return
    adds = [p for st, p in ch if st in ("A", "M", "??", "R")]
    dels = [p for st, p in ch if st == "D"]
    print(f"{len(adds)} added/modified, {len(dels)} deleted")
    for st, p in ch[:40]:
        print(" ", st, p)
    if len(ch) > 40:
        print(f"  ... and {len(ch) - 40} more")
    if mode == "--list":
        return
    os.makedirs(OUT, exist_ok=True)
    name = f"publish_{dt.datetime.now().strftime('%Y%m%d_%H%M')}.tar.gz"
    path = os.path.join(OUT, name)
    with tarfile.open(path, "w:gz") as tf:
        for p in adds:
            tf.add(os.path.join(ROOT, p), arcname=p)
        for fname, lines in (("MANIFEST.txt", [f"{st}\t{p}" for st, p in ch]), ("DELETE.txt", dels)):
            tmp = os.path.join(OUT, "." + fname)
            open(tmp, "w").write("\n".join(lines) + "\n")
            tf.add(tmp, arcname="_publish/" + fname)
            os.remove(tmp)
    mb = os.path.getsize(path) / 1e6
    print(f"\nBundle: {path} ({mb:.1f} MB)")
    if mb > 40:
        print("TOO BIG for one CloudAgent launch (46 MB limit): split it or attach in two steps.")
        sys.exit(1)


if __name__ == "__main__":
    main()
