import type { Metadata } from "next";
import Link from "next/link";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export const metadata: Metadata = {
  title: "Disclaimer - PsyPost",
  description: "Disclaimer for PsyPost",
};

export default function DisclaimerPage() {
  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>Disclaimer</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">Disclaimer</h1>
            <div className="jeg_post_content">
              <p>
                The information provided by PsyPost ("we," "us," or "our") on
                our website is for general informational purposes only. All
                information on the site is provided in good faith, however we
                make no representation or warranty of any kind, express or
                implied, regarding the accuracy, adequacy, validity, reliability,
                availability, or completeness of any information on the site.
              </p>
              <p>
                Under no circumstance shall we have any liability to you for any
                loss or damage of any kind incurred as a result of the use of
                the site or reliance on any information provided on the site.
                Your use of the site and your reliance on any information on the
                site is solely at your own risk.
              </p>
              <p>
                The site may contain links to other websites or content
                belonging to or originating from third parties or links to
                websites and features in banners or other advertising. Such
                external links are not investigated, monitored, or checked for
                accuracy, adequacy, validity, reliability, availability, or
                completeness by us.
              </p>
            </div>
          </article>
        </div>
      </div>
      <SiteFooter />
    </>
  );
}
