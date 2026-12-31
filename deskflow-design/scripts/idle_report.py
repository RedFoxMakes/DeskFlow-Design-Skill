#!/usr/bin/env python3
"""Summarize a DeskFlow idle-sampling CSV without starting the app."""
import argparse
import csv
import json
import math
import re
from pathlib import Path

FIELDS = ("构建", "场景与轮次", "轮次总时长（秒）", "轮次 CPU（%）",
          "每秒中断唤醒", "区间序号", "约5秒 CPU（%）")


def number(value):
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ValueError("需使用非负有限数")
    return result


def parse(stream):
    reader = csv.DictReader(stream, strict=True)
    if not reader.fieldnames or set(FIELDS) != set(reader.fieldnames):
        raise ValueError("仅接受规定的七列匿名空闲采样，请核对 CSV 表头")
    if len(set(reader.fieldnames)) != len(reader.fieldnames):
        raise ValueError("表头有重复列")
    groups = {}
    for row in reader:
        try:
            if None in row or None in row.values():
                raise ValueError("字段数不匹配")
            build, tag, seconds, cpu, wake, idx, peak = [row[k].strip() for k in FIELDS]
            match = re.fullmatch(r"(.*[^0-9])([0-9]+)", tag)
            if not re.fullmatch(r"[A-Za-z0-9._-]{1,24}", build) or not match or len(tag) > 24 or not re.fullmatch(r"[A-Za-z0-9_一-鿿-]+", tag):
                raise ValueError("需提供构建及带数字轮号的场景名")
            name, run = match.groups()
            seconds, idx = number(seconds), int(idx)
            if seconds <= 0 or idx < 1:
                raise ValueError("时长和区间序号须为正")
            stats = (seconds, number(cpu), number(wake) if wake else None)
            runs = groups.setdefault((build, name), {})
            previous, slices = runs.setdefault(int(run), (stats, {}))
            if previous != stats:
                raise ValueError("同一轮的时长、CPU 或唤醒率不一致")
            if idx in slices:
                raise ValueError("同一轮内的区间序号重复")
            slices[idx] = number(peak)
        except ValueError as exc:
            raise ValueError(f"第 {reader.line_num} 行字段无效或轮次区间冲突") from None
    if not groups:
        raise ValueError("没有采样数据")
    return groups


def summarize(stream):
    report = []
    for (build, name), runs in parse(stream).items():
        for run, (_, slices) in runs.items():
            if len(slices) != max(slices):
                raise ValueError("轮内区间序号不连续")
        stats = [values for values, _ in runs.values()]
        seconds = math.fsum(s[0] for s in stats)

        def weighted(field):
            if any(s[field] is None for s in stats):
                return None
            return round(math.fsum((s[0] / seconds) * s[field] for s in stats), 3)

        peak, run, interval = max((value, run, i) for run, (_, slices) in runs.items()
                                  for i, value in slices.items())
        report.append({
            "构建": build, "场景": name, "轮数": len(runs),
            "区间数": sum(len(slices) for _, slices in runs.values()),
            "时长秒": round(seconds, 3), "加权CPU%": weighted(1),
            "最高区间CPU%": round(peak, 3), "峰值轮次": run,
            "峰值区间": interval, "加权唤醒/秒": weighted(2),
        })
    return report


def main():
    parser = argparse.ArgumentParser(description="按构建与场景复算 DeskFlow 空闲采样，输出 JSON")
    parser.add_argument("csv", type=Path, help="UTF-8 空闲采样 CSV 路径")
    args = parser.parse_args()
    try:
        with args.csv.open("r", encoding="utf-8-sig", newline="") as stream:
            report = summarize(stream)
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, UnicodeError, OverflowError, csv.Error):
        parser.error("采样文件无法读取或格式不合法")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
