#!/usr/bin/python3
"""Writes packaging/licenses/wgpu-native.txt: the licences of the graphics library that EXON's downloads hold.

    tools/library-licenses.py SOURCE

SOURCE is a checkout of https://github.com/gfx-rs/wgpu-native at the version setup.sh names. Needs cargo.
Run it again whenever that version changes.
"""
import json, os, re, subprocess, sys

source = sys.argv[1]
meta = json.loads(subprocess.run(["cargo", "metadata", "--locked", "--format-version", "1", "--filter-platform", "x86_64-unknown-linux-gnu"],
                                 cwd=source, check=True, stdout=subprocess.PIPE).stdout)
packages = {p["id"]: p for p in meta["packages"]}
nodes = {n["id"]: n for n in meta["resolve"]["nodes"]}
# What ends up in the library: everything but the crates that only build or test it.
used, todo = set(), [meta["resolve"]["root"]]
while todo:
    at = todo.pop()
    if at not in used:
        used.add(at)
        todo += [d["pkg"] for d in nodes[at]["deps"] if any(k["kind"] is None for k in d["dep_kinds"])]


def texts(p):
    """The licence files that count for a crate: one is enough where it offers a choice, and MIT is the shortest."""
    folder = os.path.dirname(p["manifest_path"])
    files = sorted(f for f in os.listdir(folder) if re.match(r"(licen[sc]e|copying|unlicense)", f, re.I))
    mit = [f for f in files if "MIT" in f.upper()]
    # `A AND B` needs both.
    both = [f for f in files if "UNICODE" in f.upper()]
    return [open(os.path.join(folder, f), encoding="utf-8").read().strip() for f in (mit + both or files[:1])]


crates = sorted((packages[i] for i in used), key=lambda p: (p["name"], p["version"]))
label = lambda p: f"{p['name']} {p['version']}" if p["name"] != "wgpu-native" else "wgpu-native"
by_text, without = {}, []
for p in crates:
    found = texts(p)
    for t in found: by_text.setdefault(t, []).append(label(p))
    if not found: without.append(p)

out = ["EXON's downloads hold wgpu-native (https://github.com/gfx-rs/wgpu-native), which is made of the parts below.",
       "Where a part offers a choice of licences, EXON uses it under the MIT License.", ""]
out += [f"  {label(p)}: {p['license']}" for p in crates]
out += ["  the Rust standard library: MIT OR Apache-2.0, Copyright (c) The Rust Project Contributors", ""]
if without:
    out += ["These come without a licence file and name only their licence and authors:", ""]
    out += [f"  {label(p)}: {p['license']}, {', '.join(re.sub(r' *<[^>]*>', '', a) for a in p['authors']) or p['repository']}" for p in without]
    out += [""]
for text, names in sorted(by_text.items(), key=lambda kv: kv[1]):
    out += ["-" * 100, ", ".join(names), "", text, ""]
target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../packaging/licenses/wgpu-native.txt")
with open(target, "w", encoding="utf-8") as f: f.write("\n".join(line.rstrip() for line in "\n".join(out).splitlines()) + "\n")
print(f"{len(crates)} parts, {len(by_text)} licence texts, {len(without)} without a file")
