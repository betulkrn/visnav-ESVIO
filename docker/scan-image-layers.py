#!/usr/bin/env python3
"""Scan ALL layers of an image (not only the top container layer) for personal files /
credentials. Reads the `docker save` stream without writing it to disk.

    docker save IMAGE | python3 docker/scan-image-layers.py [EXTRA_REGEX]

A file deleted in an upper layer (whiteout) still exists in the lower layer of the
archive; `docker diff` and `docker cp` do not see it.
Per layer: (a) sensitive file names, (b) their whiteouts, (c) personal traces in small
text files under /root, /home, /tmp.
"""
import re
import sys
import tarfile

SENSITIVE = re.compile(
    r'(^|/)(\.bash_history|\.python_history|\.zsh_history|\.lesshst|\.viminfo|\.wget-hsts|'
    r'\.netrc|\.git-credentials|\.gitconfig|\.ssh/.*|\.gnupg/.*|\.docker/config\.json|'
    r'\.aws/.*|\.config/gh/.*|\.cache/huggingface/token|\.huggingface/token)$')
extra = sys.argv[1] if len(sys.argv) > 1 else ""
PERSONAL = re.compile(
    (r'/Users/|@gmail\.com|hf_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|'
     r'BEGIN [A-Z ]*PRIVATE KEY' + ("|" + extra if extra else "")).encode())
SCAN_DIRS = ("root/", "home/", "tmp/")
MAX_BYTES = 2_000_000

outer = tarfile.open(fileobj=sys.stdin.buffer, mode="r|")
n_layers = 0
findings = 0
for m in outer:
    if not m.isfile():
        continue
    name = m.name
    if not (name.endswith("layer.tar") or name.startswith("blobs/sha256/")):
        continue
    f = outer.extractfile(m)
    try:
        inner = tarfile.open(fileobj=f, mode="r|*")
        members = iter(inner)
        first = next(members, None)
    except tarfile.TarError:
        continue  # config/manifest blob, not a layer
    n_layers += 1
    sens, wh, pers = [], [], []
    nfiles = 0

    def visit(e):
        p = e.name.lstrip("./")
        base = p.rsplit("/", 1)[-1]
        if base.startswith(".wh."):
            target = p[: len(p) - len(base)] + base[4:]
            if SENSITIVE.search(target):
                wh.append(target)
            return
        if SENSITIVE.search(p):
            sens.append("%s (%d B)" % (p, e.size))
        if e.isfile() and p.startswith(SCAN_DIRS) and 0 < e.size <= MAX_BYTES:
            data = inner.extractfile(e).read()
            if b"\x00" not in data[:4096] and PERSONAL.search(data):
                pers.append(p)
    if first is not None:
        nfiles += 1
        visit(first)
    for e in members:
        nfiles += 1
        visit(e)
    tag = name.split("/")[-1][:16] if name.startswith("blobs/") else name.split("/")[0][:16]
    print("## layer %s  (%d entries)" % (tag, nfiles))
    for title, lst in (("sensitive file", sens), ("sensitive file WHITEOUT (in lower layer)", wh),
                       ("personal trace (text)", pers)):
        if lst:
            findings += len(lst)
            print("   %s:" % title)
            for x in lst[:50]:
                print("     - " + x)
            if len(lst) > 50:
                print("     ... (+%d)" % (len(lst) - 50))
print("## total: %d layers, %d findings" % (n_layers, findings))
