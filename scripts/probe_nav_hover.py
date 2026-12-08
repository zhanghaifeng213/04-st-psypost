"""Measure the desktop nav hover underline (::before) before and after hover."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path(__file__).resolve().parent.parent / "docs" / "research" / "psypost"
URL = "https://www.psypost.org/"

JS = """
() => {
  const a = document.querySelector('.jeg_main_menu > li > a');
  const cs = getComputedStyle(a, '::before');
  const r = a.getBoundingClientRect();
  return {
    color: getComputedStyle(a).color,
    before: {
      content: cs.content, position: cs.position, width: cs.width, height: cs.height,
      top: cs.top, left: cs.left, right: cs.right, bottom: cs.bottom,
      backgroundColor: cs.backgroundColor, opacity: cs.opacity, transform: cs.transform,
      transition: cs.transition,
    },
    aRect: { x: r.x, y: r.y, w: r.width, h: r.height },
  };
}
"""


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        for _ in range(4):
            page.goto(URL, wait_until="load")
            page.wait_for_timeout(3800)
            if page.evaluate(
                "() => getComputedStyle(document.querySelector('.jeg_footer_primary')).padding !== '0px'"
            ):
                break
        before = page.evaluate(JS)
        page.hover(".jeg_main_menu > li > a")
        page.wait_for_timeout(700)
        after = page.evaluate(JS)
        browser.close()
    (RES / "nav-hover.json").write_text(
        json.dumps({"before": before, "after": after}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print("before", json.dumps(before, ensure_ascii=False))
    print("after ", json.dumps(after, ensure_ascii=False))


main()
