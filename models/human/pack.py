"""Packs the parts of MakeHuman's base that people.py uses (body, shapes, skeleton, weights: all CC0) into base.npz.
Usage: python pack.py <checkout of github.com/makehumancommunity/makehuman> <base.npz>"""
import json
import re
import sys
from pathlib import Path

import numpy as np

data, out = Path(sys.argv[1]) / "makehuman/data", sys.argv[2]
v, faces, group = [], {}, None
for line in open(data / "3dobjs/base.obj"):
    kind, _, rest = line.partition(" ")
    if kind == "v":
        v.append([float(x) for x in rest.split()])
    elif kind == "g":
        group = rest.strip()
    elif kind == "f" and group in ("body", "helper-l-eye", "helper-r-eye"):
        faces.setdefault(group, []).append([int(x.split("/")[0]) - 1 for x in rest.split()])
turn = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], -1) * 0.1  # noqa: E731  decimetres with Y up, looking to +Z
v = turn(np.array(v))

rig, weights = json.loads((data / "rigs/default.mhskel").read_text()), json.loads((data / "rigs/default_weights.mhw").read_text())["weights"]
bones = rig["bones"]
# What is used of it: the body, the eyes, and the small cubes that say where the joints are.
used = sorted({i for group in faces.values() for f in group for i in f} | {i for joint in rig["joints"].values() for i in joint})
new = np.full(len(v), -1)
new[used] = np.arange(len(used))
v = v[used]

names, start, index, delta = [], [0], [], []
for f in sorted((data / "targets").rglob("*.target")):
    rows = np.array([[float(x) for x in line.split()] for line in open(f) if line.strip() and not line.startswith("#")])
    if not len(rows):
        print('empty', f.name)
        continue
    names.append(f.stem if f.parent.name not in ("height", "proportions") else f"{f.parent.name}-{f.stem}")
    rows = rows[(new[rows[:, 0].astype(int)] >= 0) & (np.abs(rows[:, 1:]).max(1) > 0.0006)]
    index.append(new[rows[:, 0].astype(int)].astype(np.uint16))
    assert np.abs(rows[:, 1:]).max() * 0.1 * 20_000 < 32_000
    delta.append(np.round(turn(rows[:, 1:]) * 20_000).astype(np.int16))
    start.append(start[-1] + len(rows))


def kept(name):
    """The muscles of the face move with the head, and the toes with the foot, in its boot."""
    while name not in ("head", "jaw") and re.match(r"(toe|levator|oculi|orbicularis|oris|risorius|special|temporalis|tongue|breast|eye)", name):
        name = bones[name]["parent"]
    return name


order = []
for b in bones:
    if kept(b) == b:
        chain = [b]
        while bones[chain[-1]]["parent"]:
            chain.append(kept(bones[chain[-1]]["parent"]))
        order += [c for c in chain[::-1] if c not in order]
joints = lambda end: [new[rig["joints"][bones[b][end]]] for b in order]  # noqa: E731
total = np.zeros((len(v), len(order)))
for b, pairs in weights.items():
    for i, w in pairs:
        if new[i] >= 0:
            total[new[i], order.index(kept(b))] += w
total /= np.maximum(total.sum(1, keepdims=True), 1e-9)
at = np.argwhere(total > 0.002)
flat = lambda lists: (np.concatenate(lists).astype(np.uint16), np.cumsum([0] + [len(x) for x in lists]).astype(np.int32))  # noqa: E731
np.savez_compressed(out, v=v.astype(np.float32), body=new[np.array(faces["body"])].astype(np.uint16), eyes=new[np.array(faces["helper-l-eye"] + faces["helper-r-eye"])].astype(np.uint16),
                    names=np.array(names), start=np.array(start, np.int32), index=np.concatenate(index), delta=np.concatenate(delta), bones=np.array(order),
                    parents=np.array([-1 if not bones[b]["parent"] else order.index(kept(bones[b]["parent"])) for b in order], np.int16),
                    heads=flat(joints("head"))[0], heads_at=flat(joints("head"))[1], tails=flat(joints("tail"))[0], tails_at=flat(joints("tail"))[1],
                    at=at.astype(np.uint16), weight=np.round(total[tuple(at.T)] * 65535).astype(np.uint16))
print(len(names), "shapes", len(order), "bones", Path(out).stat().st_size // 1000, "kB", "height", np.ptp(v[:13380, 2]))
