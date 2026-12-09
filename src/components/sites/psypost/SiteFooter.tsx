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
                <a href={FOOTER.aboutLink.href}>{FOOTER.aboutLink.text}</a>
              </p>
            </div>
          </div>
          {FOOTER.menus.map((menu) => (
            <div key={menu.id} className="footer_column">
              <div className="widget_nav_menu">
                <ul>
                  {menu.items.map((item) => (
                    <li key={item.text}>
                      <a href={item.href}>{item.text}</a>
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
