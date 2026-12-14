#!/usr/bin/env python3
"""Render a Micro carousel (or reel frames) from a JSON spec with the house template.

Usage:
  python3 engine/render_carousel.py SPEC.json OUT_DIR

SPEC.json:
{
  "tag": "PLAYBOOK",                 # small pill top right (optional)
  "format": "post",                  # "post" = 1080x1350 carousel, "reel" = 1080x1920 frames
  "slides": [ {"kind": "cover", ...}, {"kind": "point", ...}, ... ],
  "variants": {                      # optional per-platform overrides, keyed by subfolder
    "ig": {"replace_last": {"kind": "end", "title": "...", "cta": "Comment FILES"}},
    "tt": {"replace_last": {"kind": "end", "title": "...", "cta": "Follow for more"}}
  }
}
Writes OUT_DIR/<variant>/01.jpg ... (or OUT_DIR/01.jpg when there are no variants).
Slide kinds and fields are documented at the top of engine/templates/carousel.html.
"""
import json, sys, copy, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
TEMPLATE = ROOT / "templates" / "carousel.html"


def render(spec, out_dir, page):
    out_dir.mkdir(parents=True, exist_ok=True)
    h = 1920 if spec.get("format") == "reel" else 1350
    page.set_viewport_size({"width": 1080, "height": h})
    page.goto(TEMPLATE.as_uri())
    page.evaluate("s => window.renderSpec(s)", spec)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    n = len(spec["slides"])
    for i in range(1, n + 1):
        el = page.locator(f"#s{i}")
        el.screenshot(path=str(out_dir / f"{i:02d}.jpg"), type="jpeg", quality=92)
        # overflow check: warn if any text block runs past the slide
        over = page.evaluate(
            f"(() => {{const s=document.getElementById('s{i}'); const b=s.querySelector('.body'); return b.scrollHeight > b.clientHeight + 2;}})()")
        if over:
            print(f"WARNING: slide {i} overflows; shorten its text", file=sys.stderr)
    return n


def main():
    spec = json.load(open(sys.argv[1]))
    out = pathlib.Path(sys.argv[2])
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(device_scale_factor=1)
        variants = spec.get("variants")
        if not variants:
            print(render(spec, out, page), "slides ->", out)
        else:
            for name, ov in variants.items():
                s = copy.deepcopy(spec)
                s.pop("variants", None)
                if "replace_last" in ov:
                    s["slides"][-1] = ov["replace_last"]
                for k in ("tag", "handle"):
                    if k in ov:
                        s[k] = ov[k]
                print(name, render(s, out / name, page), "slides ->", out / name)
        b.close()


if __name__ == "__main__":
    main()
