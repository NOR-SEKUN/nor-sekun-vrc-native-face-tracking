"""Read two UTF-8 CSVs with renderer,shape,weight. Exit 0 = match, 1 = differences, 2 = invalid input."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path


def read_weights(path):
    data = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if len(set(header)) != len(header) or not {"renderer", "shape", "weight"} <= set(header):
            raise ValueError(f"{path}: 需要唯一列名 renderer,shape,weight")
        for row in reader:
            key = (row["renderer"], row["shape"])
            if None in row or not all(s and s.strip() for s in key) or not row["weight"]:
                raise ValueError(f"{path}:{reader.line_num} 缺项或分隔符错误")
            if key in data:
                raise ValueError(f"{path}:{reader.line_num} 重复键 {key!r}")
            value = float(row["weight"])
            if not math.isfinite(value):
                raise ValueError(f"{path}:{reader.line_num} 非有限权重")
            data[key] = value
    if not data:
        raise ValueError(f"{path}: 空快照")
    return data


def compare(before, after, tolerance=0.0):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("容差必须有限且非负")
    old, new = read_weights(before), read_weights(after)
    issues = []
    matched = 0
    delta = 0.0
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key), new.get(key)
        if b is None:
            reason = "原键缺失"
        elif a is None:
            if abs(b) <= tolerance:
                continue
            reason = "新增键非零"
        else:
            delta = max(delta, abs(b - a))
            if abs(b - a) <= tolerance:
                matched += 1
                continue
            reason = "权重改变"
        issues.append(dict(renderer=key[0], shape=key[1], before=a, after=b, reason=reason))
    return dict(ok=not issues, original=len(old), total=len(new), matched=matched,
                added=len(new.keys()-old.keys()), max_shared_delta=delta, tolerance=tolerance, issues=issues)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--tolerance", type=float, default=0.0)
    args = ap.parse_args()
    try:
        output = compare(args.before, args.after, args.tolerance)
        print(json.dumps(output, ensure_ascii=False, allow_nan=False, indent=2))
    except (ValueError, OSError, csv.Error) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    sys.exit(0 if output["ok"] else 1)
