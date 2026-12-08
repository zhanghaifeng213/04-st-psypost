import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const out = {};
  const sels = ['.jeg_main', '.jeg_section', '.jeg_block_container', '.jeg_posts', '.jeg_post',
                '.jeg_inner_post', '.jeg_thumb', '.thumbnail-container', '.thumbnail-container img',
                '.jeg_postblock_content', '.jeg_post_category', '.jeg_post_category a',
                '.jeg_post_title', '.jeg_post_title a', '.jeg_post_meta', '.jeg_meta_date',
                '.jeg_meta_date i', '.jeg_block_navigation', '.jeg_block_loadmore',
                '.jeg_block_loadmore a'];
  for (const sel of sels) {
    const el = document.querySelector(sel);
    if (!el) { out[sel] = null; continue; }
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    out[sel] = {
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      display: s.display, float: s.float, position: s.position,
      width: s.width, height: s.height, margin: s.margin, padding: s.padding,
      fontSize: s.fontSize, lineHeight: s.lineHeight, fontWeight: s.fontWeight,
      letterSpacing: s.letterSpacing, color: s.color, textTransform: s.textTransform,
      background: s.backgroundColor, objectFit: s.objectFit, verticalAlign: s.verticalAlign,
      border: s.border, borderRadius: s.borderRadius, boxShadow: s.boxShadow,
      overflow: s.overflow, whiteSpace: s.whiteSpace, textAlign: s.textAlign
    };
  }
  return out;
}
"""

CHECK = "() => getComputedStyle(document.querySelector('.jeg_footer_primary')).padding"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for vw in (1440, 1024, 768, 640, 375):
        ctx = browser.new_context(viewport={"width": vw, "height": 900})
        page = ctx.new_page()
        data = None
        for attempt in range(4):
            page.goto(URL, wait_until="load", timeout=120000)
            page.wait_for_timeout(3500)
            pad = page.evaluate(CHECK)
            print(vw, "attempt", attempt, "padding:", pad)
            if pad != "0px":
                data = page.evaluate(JS)
                break
        if data is None:
            print("FAILED", vw)
        else:
            (RES / f"card-{vw}.json").write_text(
                json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
            )
        ctx.close()
    browser.close()
