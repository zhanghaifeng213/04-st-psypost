import Link from "next/link";
import { FOOTER, SOCIALS } from "@/data/psypost";
import { SocialIcons } from "./SocialIcons";

export function SiteFooter() {
  return (
    <footer className="jeg_footer_content">
      <div className="container">
        <div className="jeg_footer_primary">
          <div className="footer_column">
            <div className="jeg_about">
              <p>
                {FOOTER.about}{" "}
                <Link href={FOOTER.aboutLink.href}>{FOOTER.aboutLink.text}</Link>
              </p>
            </div>
          </div>
          {FOOTER.menus.map((menu) => (
            <div key={menu.id} className="footer_column">
              <div className="widget_nav_menu">
                <ul>
                  {menu.items.map((item) => (
                    <li key={item.text}>
                      {item.href.startsWith("http") ? (
                        <a href={item.href} target="_blank" rel="noopener noreferrer">{item.text}</a>
                      ) : (
                        <Link href={item.href}>{item.text}</Link>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))}
        </div>
        <div className="jeg_footer_secondary">
          <div className="footer_right">
            <p className="copyright">{FOOTER.copyright}</p>
            <div className="jeg_social_icon_block">
              <SocialIcons links={SOCIALS} />
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}
