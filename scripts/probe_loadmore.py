import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const a = document.querySelector('.jeg_block_loadmore a');
  const range = document.createRange();
  range.selectNodeContents(a);
  const tr = range.getBoundingClientRect();
  const ar = a.getBoundingClientRect();
  const cs = getComputedStyle(a);
  const before = getComputedStyle(a, '::before');
  const after = getComputedStyle(a, '::after');
  return {
    aRect: {x: +ar.x.toFixed(2), y: +ar.y.toFixed(2), w: +ar.width.toFixed(2), h: +ar.height.toFixed(2)},
    textRect: {x: +tr.x.toFixed(2), y: +tr.y.toFixed(2), w: +tr.width.toFixed(2), h: +tr.height.toFixed(2)},
    a: {fontSize: cs.fontSize, lineHeight: cs.lineHeight, letterSpacing: cs.letterSpacing,
        textTransform: cs.textTransform, padding: cs.padding, width: cs.width, minWidth: cs.minWidth,
        border: cs.border, borderRadius: cs.borderRadius, boxShadow: cs.boxShadow, color: cs.color,
        background: cs.backgroundColor, display: cs.display, whiteSpace: cs.whiteSpace,
        fontFamily: cs.fontFamily, fontWeight: cs.fontWeight, textAlign: cs.textAlign},
    before: {content: before.content, position: before.position, width: before.width, height: before.height,
             top: before.top, left: before.left, right: before.right, marginRight: before.marginRight,
             background: before.backgroundColor},
    after: {content: after.content, position: after.position, width: after.width, height: after.height,
            top: after.top, left: after.left, marginLeft: after.marginLeft, background: after.backgroundColor}
  };
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    for attempt in range(4):
        page.goto(URL, wait_until="load", timeout=120000)
        page.wait_for_timeout(3500)
        if page.evaluate("() => getComputedStyle(document.querySelector('.jeg_footer_primary')).padding") != "0px":
            break
    data = page.evaluate(JS)
    (RES / "loadmore.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(data, indent=1, ensure_ascii=False))
    ctx.close()
    browser.close()
