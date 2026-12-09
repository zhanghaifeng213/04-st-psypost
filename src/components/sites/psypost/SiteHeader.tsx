"use client";

import Link from "next/link";
import { useCallback, useRef, useState } from "react";
import {
  NAV,
  HEADER_BUTTONS,
  MOBILE_MENU,
  SOCIALS,
  SITE,
} from "@/data/psypost";
import { SocialIcons } from "./SocialIcons";

export function SiteHeader() {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [mobileSearchOpen, setMobileSearchOpen] = useState(false);
  const searchInputRef = useRef<HTMLInputElement>(null);
  const mobileSearchInputRef = useRef<HTMLInputElement>(null);

  const toggleDrawer = useCallback(() => {
    setDrawerOpen((prev) => {
      const next = !prev;
      if (next) {
        document.body.classList.add("jeg_show_menu");
      } else {
        document.body.classList.remove("jeg_show_menu");
      }
      return next;
    });
  }, []);

  const closeDrawer = useCallback(() => {
    setDrawerOpen(false);
    document.body.classList.remove("jeg_show_menu");
  }, []);

  const toggleSearch = useCallback(() => {
    setSearchOpen((prev) => {
      const next = !prev;
      if (next) {
        setTimeout(() => searchInputRef.current?.focus(), 50);
      }
      return next;
    });
  }, []);

  const toggleMobileSearch = useCallback(() => {
    setMobileSearchOpen((prev) => {
      const next = !prev;
      if (next) {
        setTimeout(() => mobileSearchInputRef.current?.focus(), 50);
      }
      return next;
    });
  }, []);

  return (
    <>
      {/* Desktop header */}
      <header className="jeg_header">
        <div className="jeg_topbar">
          <div className="container">
            <div className="jeg_nav_row">
              <div className="jeg_nav_col">
                <div className="item_wrap jeg_nav_alignleft">
                  <div className="jeg_logo">
                    <h1 className="site-title">
                      <Link href="/">{SITE.title.split(" - ")[0]}</Link>
                    </h1>
                  </div>
                  <div className="jeg_main_menu_wrapper">
                    <ul className="jeg_main_menu">
                      {NAV.map((item) => (
                        <li key={item.text}>
                          <Link href={item.href}>{item.text}</Link>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
              <div className="jeg_nav_col jeg_nav_grow">
                <div className="item_wrap jeg_nav_aligncenter" />
              </div>
              <div className="jeg_nav_col">
                <div className="item_wrap jeg_nav_alignright">
                  <div className="jeg_search_wrapper">
                    <a
                      href="#"
                      className="jeg_search_toggle"
                      role="button"
                      aria-label="Search"
                      onClick={(e) => {
                        e.preventDefault();
                        toggleSearch();
                      }}
                    >
                      <i className="fa fa-search" aria-hidden="true" />
                    </a>
                    <div className={`jeg_search_form${searchOpen ? " open" : ""}`}>
                      <input
                        ref={searchInputRef}
                        type="text"
                        className="jeg_search_input"
                        placeholder="Search ..."
                        aria-label="Search"
                      />
                      <button type="button" className="jeg_search_button">
                        <i className="fa fa-search" aria-hidden="true" />
                      </button>
                    </div>
                  </div>
                  {HEADER_BUTTONS.map((btn) => (
                    <div
                      key={btn.text}
                      className={
                        btn.text === "Join" ? "jeg_button_1" : "jeg_button_2"
                      }
                    >
                      <a href={btn.href}>
                        <i className={`fa ${btn.icon}`} aria-hidden="true" />
                        {btn.text}
                      </a>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Mobile header */}
      <div className="jeg_navbar_mobile_wrapper">
        <div className="jeg_navbar_mobile">
          <div className="jeg_mobile_bottombar">
            <div className="container">
              <div className="jeg_nav_row">
                <div className="jeg_nav_left">
                  <div className="jeg_nav_item">
                    <a
                      href="#"
                      className="jeg_mobile_toggle"
                      role="button"
                      aria-label="Menu"
                      onClick={(e) => {
                        e.preventDefault();
                        toggleDrawer();
                      }}
                    >
                      <i className="fa fa-bars" aria-hidden="true" />
                    </a>
                  </div>
                  <div className="jeg_nav_item jeg_search_wrapper">
                    <a
                      href="#"
                      className="jeg_search_toggle"
                      role="button"
                      aria-label="Search"
                      onClick={(e) => {
                        e.preventDefault();
                        toggleMobileSearch();
                      }}
                    >
                      <i className="fa fa-search" aria-hidden="true" />
                    </a>
                    <div
                      className={`jeg_search_form${mobileSearchOpen ? " open" : ""}`}
                    >
                      <input
                        ref={mobileSearchInputRef}
                        type="text"
                        className="jeg_search_input"
                        placeholder="Search ..."
                        aria-label="Search"
                      />
                      <button type="button" className="jeg_search_button">
                        <i className="fa fa-search" aria-hidden="true" />
                      </button>
                    </div>
                  </div>
                </div>
                <div className="jeg_nav_center">
                  <div className="jeg_mobile_logo">
                    <h1 className="site-title">
                      <Link href="/">{SITE.title.split(" - ")[0]}</Link>
                    </h1>
                  </div>
                </div>
                <div className="jeg_nav_right" />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Mobile drawer */}
      <div className="jeg_mobile_wrapper" aria-hidden={!drawerOpen}>
        <div className="nav_wrap">
          <div className="item_main">
            <div className="jeg_aside_item jeg_button_drawer">
              <a href={MOBILE_MENU.subscribe.href} className="btn">
                <i
                  className={`fa ${MOBILE_MENU.subscribe.icon}`}
                  aria-hidden="true"
                />
                {MOBILE_MENU.subscribe.text}
              </a>
            </div>
            <div className="jeg_aside_item">
              <ul className="jeg_mobile_menu">
                {MOBILE_MENU.links.map(([text, href]) => (
                  <li key={text}>
                    {href.startsWith("http") ? (
                      <a href={href}>{text}</a>
                    ) : (
                      <Link href={href}>{text}</Link>
                    )}
                  </li>
                ))}
              </ul>
            </div>
            <div className="jeg_aside_item socials_widget">
              <SocialIcons links={SOCIALS} />
            </div>
            <div className="jeg_aside_copyright">
              <p>{MOBILE_MENU.copyright}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Overlay + close */}
      <a
        href="#"
        className="jeg_bg_overlay"
        aria-label="Close menu"
        onClick={(e) => {
          e.preventDefault();
          closeDrawer();
        }}
      />
      <a
        href="#"
        className="jeg_menu_close"
        aria-label="Close menu"
        onClick={(e) => {
          e.preventDefault();
          closeDrawer();
        }}
      >
        <span className="jegicon-cross" />
      </a>
    </>
  );
}
