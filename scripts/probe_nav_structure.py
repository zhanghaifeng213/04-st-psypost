"""Print the desktop header nav structure and box sizes."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path(__file__).resolve().parent.parent / "docs" / "research" / "psypost"
URL = "https://www.psypost.org/"

JS = """
() => {
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return { x: r.x, y: r.y, w: r.width, h: r.height, display: cs.display,
             position: cs.position, float: cs.float, clear: cs.clear,
             justify: cs.justifyContent, align: cs.alignItems, flex: cs.flex,
             padding: cs.padding, margin: cs.margin, height: cs.height };
  };
  const center = document.querySelector('.jeg_topbar .jeg_nav_center');
  const right = document.querySelector('.jeg_topbar .jeg_nav_right');
  const left = document.querySelector('.jeg_topbar .jeg_nav_left');
  const dump = (root) => {
    const out = [];
    let el = root;
    for (let i = 0; i < 4 && el; i++) {
      out.push({ tag: el.tagName, cls: el.className, box: box(el) });
      el = el.firstElementChild;
    }
    return out;
  };
  return {
    leftHtml: left ? left.outerHTML.slice(0, 600) : null,
    centerHtml: center ? center.outerHTML.slice(0, 900) : null,
    rightHtml: right ? right.outerHTML.slice(0, 900) : null,
    leftChain: dump(left),
    centerChain: dump(center),
    rightChain: dump(right),
    rowChildren: Array.from(document.querySelector('.jeg_topbar .jeg_nav_row').children).map((c) => ({
      tag: c.tagName, cls: c.className, box: box(c),
    })),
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
        data = page.evaluate(JS)
        browser.close()
    (RES / "nav-structure.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(data["leftHtml"])
    print()
    print(data["centerHtml"])
    print()
    print(data["rightHtml"])
    print()
    for key in ("leftChain", "centerChain", "rightChain", "rowChildren"):
        print("=====", key)
        for item in data[key]:
            print(" ", item["tag"], item["cls"], item["box"])


main()
