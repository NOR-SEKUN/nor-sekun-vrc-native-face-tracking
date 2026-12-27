"""Build an offline review page from an explicit, local JSON evidence manifest."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import sys
from verify_weights import compare


def require_text(value, key):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("缺少文本字段 " + key)
    return value


def build(manifest, output):
    folder = manifest.resolve().parent
    original = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(original, dict):
        raise ValueError("清单应为对象")
    data = {k: require_text(original.get(k), k) for k in ("title", "stage", "source", "candidate")}
    media = {}

    def local(name):
        name = require_text(name, "相对路径")
        if name.startswith(("/", "\\")) or ":" in name or ".." in Path(name).parts:
            raise ValueError("仅允许清单目录中的相对路径")
        path = (folder / name).resolve()
        if folder not in path.parents or not path.is_file():
            raise ValueError("路径越界或文件不存在 " + name)
        return path

    def image(name):
        if not name:
            return None
        if name in media:
            return media[name][0]
        raw = local(name).read_bytes()
        if raw.startswith(b"\x89PNG\r\n\x1a\n"):
            mime = "image/png"
        elif raw.startswith(b"\xff\xd8\xff"):
            mime = "image/jpeg"
        else:
            raise ValueError("仅支持 PNG 和 JPEG")
        key = "p" + str(len(media))
        media[name] = key, "data:" + mime + ";base64," + base64.b64encode(raw).decode("ascii")
        return key

    items, ids = [], set()
    if not isinstance(original.get("items"), list) or not original["items"]:
        raise ValueError("至少需要一个评审项")
    for item in original["items"]:
        if not isinstance(item, dict):
            raise ValueError("条目应为对象")
        entry = {k: require_text(item.get(k), k) for k in ("id", "title", "prompt", "evidence")}
        key = entry["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,62}", key) or key in ids:
            raise ValueError("标识重复或非法 " + key)
        ids.add(key)
        entry.update(before=image(item.get("before")), after=image(item.get("after")))
        if entry["before"] and not entry["after"]:
            raise ValueError("双图对比需要 after，单张样图只填 after")
        items.append(entry)
    data["items"] = items
    data["images"] = {k: v for k, v in media.values()}
    for k in ("facts", "risks", "choices"):
        values = original.get(k, [])
        if not isinstance(values, list):
            raise ValueError(k + " 应为文本数组")
        data[k] = [require_text(v, k) for v in values]
    if len(data["choices"]) != len(set(data["choices"])) or len(data["choices"]) < 2:
        raise ValueError("请提供至少两个不同的人工选项")
    if "weights" in original:
        w = original["weights"]
        if not isinstance(w, dict):
            raise ValueError("weights 应为对象")
        data["weights"] = compare(local(w.get("before")), local(w.get("after")), float(w.get("tolerance", 0.0)))
    canonical = json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False)
    data["reviewId"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    content = json.dumps(data, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = (Path(__file__).resolve().parents[1] / "assets" / "review.html").read_text(encoding="utf-8")
    if template.count("__REVIEW_DATA__") != 1 or output.suffix.lower() != ".html":
        raise ValueError("模板无效或输出后缀不是 .html")
    with output.open("x", encoding="utf-8") as dest:
        dest.write(template.replace("__REVIEW_DATA__", content))
    print(f"{len(items)} 项 / {len(media)} 张图 / {data['reviewId'][:12]} / {output}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    try:
        build(args.manifest, args.output)
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        sys.exit(str(exc))
