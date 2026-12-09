import type { Metadata } from "next";
import Link from "next/link";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export const metadata: Metadata = {
  title: "Privacy policy - PsyPost",
  description: "Privacy policy for PsyPost",
};

export default function PrivacyPolicyPage() {
  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>Privacy policy</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">Privacy policy</h1>
            <div className="jeg_post_content">
              <p>
                <em>Last updated: November 17, 2025</em>
              </p>
              <h2>Introduction</h2>
              <p>
                Welcome to PsyPost. This Privacy Policy explains how PsyPost
                Media Inc. ("Company", "We", "Us", "Our") collects, uses, and
                discloses your information when you use our website, PsyPost (the
                "Service"). It also informs you of your privacy rights and how
                the law protects you.
              </p>
              <p>
                By using the Service, you acknowledge that you have read and
                understood the collection and use of information in accordance
                with this Privacy Policy.
              </p>
              <h2>Summary of How We Use Your Data</h2>
              <table className="jeg_data_table">
                <thead>
                  <tr>
                    <th>Purpose</th>
                    <th>Data We Use</th>
                    <th>Legal Basis (for GDPR)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>To provide and manage the Service</td>
                    <td>Name, Email, Password, Usage Data, Cookies</td>
                    <td>Performance of a contract, Legitimate interest</td>
                  </tr>
                  <tr>
                    <td>To communicate with you</td>
                    <td>Name, Email address</td>
                    <td>Legitimate interest, Consent</td>
                  </tr>
                  <tr>
                    <td>For email marketing &amp; newsletters</td>
                    <td>Name, Email address</td>
                    <td>Consent</td>
                  </tr>
                  <tr>
                    <td>For analytics and improvement</td>
                    <td>Usage Data, Cookie data, Approximate Geolocation</td>
                    <td>Legitimate interest, Consent</td>
                  </tr>
                  <tr>
                    <td>For advertising</td>
                    <td>Usage Data, Cookie data, Approximate Geolocation</td>
                    <td>Legitimate interest, Consent</td>
                  </tr>
                  <tr>
                    <td>To process transactions</td>
                    <td>Name, Email, Billing Address, Purchase History</td>
                    <td>Performance of a contract</td>
                  </tr>
                  <tr>
                    <td>To comply with legal obligations</td>
                    <td>As required by law</td>
                    <td>Legal obligation</td>
                  </tr>
                </tbody>
              </table>
              <h2>1. Definitions</h2>
              <ul>
                <li>
                  <strong>Account:</strong> A unique account created for You to
                  access our Service (e.g., for our newsletter or WordPress).
                </li>
                <li>
                  <strong>Company:</strong> PsyPost Media Inc., 3017 Douglas
                  Blvd, STE 300, Roseville, CA 95661.
                </li>
                <li>
                  <strong>Cookies:</strong> Small files placed on Your device by
                  a website that track your browsing history and other
                  information.
                </li>
                <li>
                  <strong>Personal Data:</strong> Any information that relates to
                  an identified or identifiable individual.
                </li>
                <li>
                  <strong>Service:</strong> The PsyPost website, accessible from
                  https://www.psypost.org/
                </li>
                <li>
                  <strong>Service Provider:</strong> A third-party company that
                  processes data on Our behalf.
                </li>
                <li>
                  <strong>Usage Data:</strong> Data collected automatically from
                  Your use of the Service (e.g., IP address, pages visited).
                </li>
                <li>
                  <strong>You:</strong> The individual using our Service.
                </li>
              </ul>
              <h2>2. What Data We Collect and How</h2>
              <h3>a. Information You Provide Directly to Us</h3>
              <p>
                When you create an account, subscribe to our newsletter, or
                contact us, we may collect personal information such as your
                name, email address, and any other information you choose to
                provide.
              </p>
            </div>
          </article>
        </div>
      </div>
      <SiteFooter />
    </>
  );
}
