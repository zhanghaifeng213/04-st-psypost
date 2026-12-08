import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const pick = (el, depth) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return {
      depth,
      tag: el.tagName.toLowerCase(),
      cls: (el.className || '').toString().slice(0, 60),
      text: (el.textContent || '').trim().slice(0, 28),
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      display: s.display, float: s.float,
      margin: s.margin, padding: s.padding,
      borderTop: s.borderTop, borderBottom: s.borderBottom,
      fontSize: s.fontSize, lineHeight: s.lineHeight, fontWeight: s.fontWeight,
      color: s.color, textAlign: s.textAlign
    };
  };
  const out = [];
  const root = document.querySelector('.jeg_footer_primary');
  const walk = (el, depth) => {
    if (depth > 6) return;
    out.push(pick(el, depth));
    for (const c of el.children) walk(c, depth + 1);
  };
  walk(root, 0);
  return out;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for vw in (960, 375):
        ctx = browser.new_context(viewport={"width": vw, "height": 900})
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(2500)
        data = page.evaluate(JS)
        (RES / f"footer-primary-{vw}.json").write_text(
            json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
        )
        print("done", vw)
        ctx.close()
    browser.close()
