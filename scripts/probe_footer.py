import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const pick = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return {
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      display: s.display, float: s.float, position: s.position,
      width: s.width, height: s.height, margin: s.margin, padding: s.padding,
      fontSize: s.fontSize, lineHeight: s.lineHeight, textAlign: s.textAlign,
      borderTop: s.borderTop, color: s.color, clear: s.clear
    };
  };
  const out = {};
  for (const sel of ['.jeg_footer_content', '.jeg_footer_primary', '.footer_column',
                     '.jeg_footer_secondary', '.footer_right', '.footer_right .copyright',
                     '.jeg_social_icon_block', '.jeg_social_icon_block a']) {
    out[sel] = pick(document.querySelector(sel));
  }
  return out;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for vw in (1440, 960, 768, 375):
        ctx = browser.new_context(viewport={"width": vw, "height": 900})
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(2500)
        data = page.evaluate(JS)
        (RES / f"footer-{vw}.json").write_text(
            json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
        )
        print("done", vw)
        ctx.close()
    browser.close()
