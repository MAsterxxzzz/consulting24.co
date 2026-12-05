#!/usr/bin/env python3
"""
apply_lead_forms.py — add the lead form block (scripts/lead_form.py) to every English licensing page
and make the page's WhatsApp links name the page. Idempotent: a page that already carries the
LEAD_FORM_START marker gets its block replaced, never doubled.

Scope: top-level */index.html that has the FAQ section (= generated licensing pages), excluding
redirect stubs, translations (zh/es/ar), the chauffeur section, blog and news.

    python3 scripts/apply_lead_forms.py            # apply
    python3 scripts/apply_lead_forms.py --dry-run  # report only
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lead_form import MARK_END, MARK_START, lead_form_html, rewrite_wa_links  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"zh", "es", "ar", "blog", "news", "luxury-chauffeur-service-dubai", "post"}
FAQ = '<section class="faq">'
_BLOCK = re.compile(re.escape(MARK_START) + r".*?" + re.escape(MARK_END), re.S)


def main():
    dry = "--dry-run" in sys.argv
    added = replaced = skipped = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "*", "index.html"))):
        slug = os.path.basename(os.path.dirname(path))
        if slug in SKIP:
            continue
        h = open(path, encoding="utf-8").read()
        if re.search(r'http-equiv="refresh"', h, re.I) or FAQ not in h:
            skipped += 1
            continue
        block = lead_form_html(slug)
        if MARK_START in h:
            new = _BLOCK.sub(lambda m: block, h, count=1)
            replaced += 1
        else:
            new = h.replace(FAQ, block + FAQ, 1)
            added += 1
        new = rewrite_wa_links(new, slug)
        if new != h and not dry:
            open(path, "w", encoding="utf-8").write(new)
    print(f"lead forms: added {added}, refreshed {replaced}, skipped {skipped}{' (dry run)' if dry else ''}")


if __name__ == "__main__":
    main()
