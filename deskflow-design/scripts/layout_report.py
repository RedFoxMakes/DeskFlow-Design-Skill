#!/usr/bin/env python3
"""Compare anonymous control rectangles and fixed-point hits across snapshots."""
import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

HEADER = ["frame", "target", "x", "y", "w", "h", "hit"]


def index(value):
    if not re.fullmatch(r"[0-9]{1,6}", value):
        raise ValueError
    return int(value)


def compare(stream, tolerance=0):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != HEADER:
        raise ValueError
    frames = {}
    for count, row in enumerate(rows, 1):
        if count > 4096 or len(row) != 7:
            raise ValueError
        frame, target, hit = map(index, (row[0], row[1], row[6]))
        rect = tuple(float(x) for x in row[2:6])
        if not all(math.isfinite(x) and abs(x) <= 1e7 for x in rect) or min(rect[2:]) <= 0:
            raise ValueError
        group = frames.setdefault(frame, {})
        if target == 0 or target in group:
            raise ValueError
        group[target] = (rect, hit)

    if len(frames) < 2 or set(frames) != set(range(len(frames))):
        raise ValueError
    base = frames[0]
    changed = []
    for frame in sorted(frames):
        group = frames[frame]
        if group.keys() != base.keys():
            raise ValueError
        for target in sorted(group):
            rect, hit = group[target]
            delta = max(abs(a - b) for a, b in zip(rect, base[target][0]))
            if delta > tolerance or hit != target:
                changed.append({"frame": frame, "target": target, "max_delta": delta,
                                "geometry_changed": delta > tolerance, "hit_changed": hit != target})
    return {"frames": len(frames), "targets": len(base), "review": changed}


def main():
    parser = argparse.ArgumentParser(description="比较同一窗口下的匿名控件矩形与固定点命中结果")
    parser.add_argument("csv", type=Path)
    parser.add_argument("--tolerance", type=float, default=0.0)
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            result = compare(stream, args.tolerance)
    except (OSError, ValueError, csv.Error, OverflowError):
        print("输入无效。检查匿名数字列、连续帧、目标集合、容差及 4096 行上限。", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 1 if result["review"] else 0


if __name__ == "__main__":
    sys.exit(main())
