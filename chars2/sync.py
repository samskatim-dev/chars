#!/usr/bin/env python3
"""Fetch the /chars2/ assets listed in assets.json into the repo.

Run by .github/workflows/chars2-sync.yml (ubuntu-latest, python3 stdlib only).
- libs   -> chars2/lib/...
- models -> chars2/models/...   (checked: starts with 'glTF')
- imgs   -> chars2/img/<name>   and, for numbered previews, chars/img/<name>
"""
import json
import os
import shutil
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAN = json.load(open(os.path.join(HERE, "assets.json"), encoding="utf-8"))


def fetch(url, dest, min_size=500, magic=None):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) >= min_size:
        if magic is None or open(dest, "rb").read(len(magic)) == magic:
            print("have", os.path.relpath(dest, ROOT), os.path.getsize(dest))
            return
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": "chars2-sync"})
    with urllib.request.urlopen(req, timeout=180) as r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            f.write(b)
    size = os.path.getsize(tmp)
    if size < min_size:
        os.remove(tmp)
        raise SystemExit("too small (%d bytes): %s" % (size, url))
    if magic is not None and open(tmp, "rb").read(len(magic)) != magic:
        os.remove(tmp)
        raise SystemExit("unexpected file type: %s" % url)
    os.replace(tmp, dest)
    print("got ", os.path.relpath(dest, ROOT), size)


def main():
    for rel, url in MAN["libs"].items():
        fetch(url, os.path.join(HERE, rel), min_size=5000)
    for rel, url in MAN["models"].items():
        fetch(url, os.path.join(HERE, rel), min_size=50000, magic=b"glTF")
    for name, url in MAN["imgs"].items():
        dest = os.path.join(HERE, "img", name)
        fetch(url, dest, min_size=5000, magic=b"\xff\xd8")
        if name[0].isdigit():
            dst2 = os.path.join(ROOT, "chars", "img", name)
            os.makedirs(os.path.dirname(dst2), exist_ok=True)
            shutil.copyfile(dest, dst2)
            print("copy", os.path.relpath(dst2, ROOT))
    print("done")


if __name__ == "__main__":
    main()
