"""Measure the mobile search popup geometry at 768 / 1024 / 375."""

import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path(__file__).resolve().parent.parent / "docs" / "research" / "psypost"
URL = "https://www.psypost.org/"

JS = """
() => {
  const q = (s) => document.querySelector(s);
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return {
      x: r.x, y: r.y, w: r.width, h: r.height,
      position: cs.position, left: cs.left, right: cs.right, top: cs.top,
      width: cs.width, padding: cs.padding, display: cs.display,
    };
  };
  return {
    navbar: box(q('.jeg_navbar_mobile')),
    bottombar: box(q('.jeg_mobile_bottombar')),
    container: box(q('.jeg_mobile_bottombar .container')),
    navRow: box(q('.jeg_mobile_bottombar .jeg_nav_row')),
    wrapper: box(q('.jeg_mobile_bottombar .jeg_search_wrapper')),
    form: box(q('.jeg_mobile_bottombar .jeg_search_form')),
    input: box(q('.jeg_mobile_bottombar .jeg_search_input')),
    button: box(q('.jeg_mobile_bottombar .jeg_search_button')),
  };
}
"""


def run(pw, width):
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": width, "height": 900})
    for attempt in range(4):
        page.goto(URL, wait_until="load")
        page.wait_for_timeout(3800)
        if page.evaluate(
            "() => getComputedStyle(document.querySelector('.jeg_footer_primary')).padding !== '0px'"
        ):
            break
    page.evaluate("() => document.querySelector('.jeg_mobile_bottombar .jeg_search_toggle').click()")
    page.wait_for_timeout(900)
    data = page.evaluate(JS)
    browser.close()
    return data


def main():
    out = {}
    with sync_playwright() as pw:
        for width in (375, 768, 1024):
            out[str(width)] = run(pw, width)
    (RES / "search-break.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    for width, data in out.items():
        print("=====", width)
        for k, v in data.items():
            print(" ", k, v)


main()
