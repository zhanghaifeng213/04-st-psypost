import type { Metadata } from "next";
import Link from "next/link";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export const metadata: Metadata = {
  title: "Terms and Conditions - PsyPost",
  description: "Terms and Conditions for PsyPost",
};

export default function TermsPage() {
  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>Terms and Conditions</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">Terms and Conditions</h1>
            <div className="jeg_post_content">
              <p>
                <em>Last updated: November 17, 2025</em>
              </p>
              <p>
                Please read these terms and conditions carefully before using
                Our Service.
              </p>
              <h2>Interpretation and Definitions</h2>
              <h3>Interpretation</h3>
              <p>
                The words of which the initial letter is capitalized have
                meanings defined under the following conditions. The following
                definitions shall have the same meaning regardless of whether
                they appear in singular or in plural.
              </p>
              <h3>Definitions</h3>
              <p>For the purposes of these Terms and Conditions:</p>
              <ul>
                <li>
                  <strong>Account</strong> means a unique account created for
                  You to access our Service or parts of our Service.
                </li>
                <li>
                  <strong>Company</strong> (referred to as either "the Company",
                  "We", "Us" or "Our" in this Agreement) refers to PsyPost Media
                  Inc., 3017 Douglas Blvd, STE 300, Roseville, CA 95661.
                </li>
                <li>
                  <strong>Country</strong> refers to: California, United States
                </li>
                <li>
                  <strong>Service</strong> refers to the Website.
                </li>
                <li>
                  <strong>Terms and Conditions</strong> (also referred as
                  "Terms") mean these Terms and Conditions that form the entire
                  agreement between You and the Company regarding the use of the
                  Service.
                </li>
                <li>
                  <strong>Website</strong> refers to PsyPost, accessible from
                  https://www.psypost.org/
                </li>
                <li>
                  <strong>You</strong> means the individual accessing or using
                  the Service, or the company, or other legal entity on behalf
                  of which such individual is accessing or using the Service, as
                  applicable.
                </li>
              </ul>
            </div>
          </article>
        </div>
      </div>
      <SiteFooter />
    </>
  );
}
