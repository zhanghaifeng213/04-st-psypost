import type { Metadata } from "next";
import Link from "next/link";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export const metadata: Metadata = {
  title: "Frequently Asked Questions - PsyPost",
  description: "Frequently Asked Questions about PsyPost",
};

export default function FAQPage() {
  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <Link href="/about/">About</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>Frequently Asked Questions</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">Frequently Asked Questions</h1>
            <div className="jeg_post_content">
              <h2>About PsyPost</h2>
              <h3>What is PsyPost?</h3>
              <p>
                PsyPost is an independent news site covering psychology and
                neuroscience research. We report on newly published studies in
                peer-reviewed journals and explain what researchers found, how
                they found it, and what the findings do and don't tell us.
              </p>
              <h3>Who runs PsyPost?</h3>
              <p>
                PsyPost was founded and is edited by Eric W. Dolan, who started
                the site as a college project during his last semester at
                Bradley University. The goal then is the same as it is now: a
                science news outlet that goes into real detail about the studies
                it covers, and that avoids the common failures of the genre.
              </p>
              <h3>Is PsyPost affiliated with any university, publisher, or advocacy organization?</h3>
              <p>
                No. PsyPost is independently owned and operated. We are not
                affiliated with any university, journal, publisher, professional
                association, political organization, or advocacy group, and no
                outside organization has any say in what we cover or how we
                cover it.
              </p>
              <h3>How long has PsyPost been publishing?</h3>
              <p>
                Since 2010. We've been covering psychology and neuroscience
                research for over a decade.
              </p>
              <h2>Editorial standards</h2>
              <h3>How do you choose which studies to cover?</h3>
              <p>
                We search through scientific journals daily to find important
                and interesting research that may have been overlooked. We focus
                on studies published in legitimate, peer-reviewed journals.
              </p>
              <h3>Do you interview study authors?</h3>
              <p>
                Yes. Our journalists routinely interview study authors to gain
                deeper insight into their findings, and we reach out to
                independent experts for objective context.
              </p>
            </div>
          </article>
        </div>
      </div>
      <SiteFooter />
    </>
  );
}
