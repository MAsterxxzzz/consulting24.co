#!/usr/bin/env python3
"""
apply_title_rewrites.py — apply config/title_rewrites.json to the published pages.

For each slug it replaces the current <title> / meta description everywhere they appear
(<title>, og:*, twitter:*, JSON-LD headline/description) and, when given, the "Short answer"
box text. The <h1> is left alone. Idempotent: a page already carrying the new title is skipped.

    python3 scripts/apply_title_rewrites.py            # apply
    python3 scripts/apply_title_rewrites.py --dry-run  # report only
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "config", "title_rewrites.json")
_H1 = re.compile(r"<h1[^>]*>.*?</h1>", re.S)
_ANS = re.compile(r'(<div class="answer-box"[^>]*><strong[^>]*>Short answer:</strong>\s*)(.*?)(</div>)', re.S)


def _variants(s: str):
    """The spellings a title/description takes inside the file: HTML-escaped, JSON-escaped, raw."""
    return [html.escape(s, quote=True), json.dumps(s)[1:-1], html.escape(s, quote=False), s]


def _swap(text: str, old: str, new: str) -> tuple[str, int]:
    n = 0
    for o, w in zip(_variants(old), _variants(new)):
        if o and o in text and o != w:
            text, k = text.replace(o, w), text.count(o)
            n += k
    return text, n


def apply(slug: str, spec: dict, dry: bool) -> str:
    path = os.path.join(ROOT, slug, "index.html")
    if not os.path.isfile(path):
        return f"{slug}: MISSING"
    h = open(path, encoding="utf-8").read()
    m = _H1.search(h)
    head, h1, tail = (h[: m.start()], m.group(0), h[m.end():]) if m else (h, "", "")
    report = []
    cur_t = html.unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip())
    cur_d = html.unescape(re.search(r'name="description" content="([^"]*)"', head).group(1))
    if spec.get("title") and spec["title"] != cur_t:
        head, a = _swap(head, cur_t, spec["title"]); tail, b = _swap(tail, cur_t, spec["title"])
        report.append(f"title x{a + b}")
    if spec.get("description") and spec["description"] != cur_d:
        head, a = _swap(head, cur_d, spec["description"]); tail, b = _swap(tail, cur_d, spec["description"])
        report.append(f"desc x{a + b}")
    if spec.get("short_answer"):
        ans = html.escape(spec["short_answer"], quote=False)
        new_tail, k = _ANS.subn(lambda mm: mm.group(1) + ans + mm.group(3), tail, count=1)
        if k and new_tail != tail:
            tail = new_tail; report.append("short answer")
    out = head + h1 + tail
    if out != h and not dry:
        open(path, "w", encoding="utf-8").write(out)
    return f"{slug}: " + (", ".join(report) if report else "no change")


def main():
    dry = "--dry-run" in sys.argv
    cfg = json.load(open(CFG, encoding="utf-8"))
    for slug, spec in cfg.items():
        if slug.startswith("_"):
            continue
        t = spec.get("title", "")
        if t and not 30 <= len(t) <= 66:
            print(f"{slug}: title length {len(t)} outside 30-66, skipped"); continue
        d = spec.get("description", "")
        if d and not 100 <= len(d) <= 165:
            print(f"{slug}: description length {len(d)} outside 100-165, skipped"); continue
        print(apply(slug, spec, dry))


if __name__ == "__main__":
    main()
