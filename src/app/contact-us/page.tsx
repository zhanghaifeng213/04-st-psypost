import type { Metadata } from "next";
import Link from "next/link";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export const metadata: Metadata = {
  title: "Contact us - PsyPost",
  description: "Contact PsyPost",
};

export default function ContactPage() {
  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>Contact us</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">Contact us</h1>
            <div className="jeg_post_content">
              <p>PsyPost values constructive feedback from readers.</p>
              <p>
                Spot an error? Have a suggestion? Use the form below to contact
                us.
              </p>
              <form className="jeg_contact_form">
                <div className="jeg_form_row">
                  <div className="jeg_form_group">
                    <label htmlFor="firstName">First</label>
                    <input type="text" id="firstName" name="firstName" />
                  </div>
                  <div className="jeg_form_group">
                    <label htmlFor="lastName">Last</label>
                    <input type="text" id="lastName" name="lastName" />
                  </div>
                </div>
                <div className="jeg_form_group">
                  <label htmlFor="email">
                    Email <span className="jeg_required">*</span>
                  </label>
                  <input type="email" id="email" name="email" required />
                </div>
                <div className="jeg_form_group">
                  <label htmlFor="message">
                    Comment or Message <span className="jeg_required">*</span>
                  </label>
                  <textarea
                    id="message"
                    name="message"
                    rows={6}
                    required
                  />
                </div>
                <button type="submit" className="jeg_submit_btn">
                  Submit
                </button>
              </form>
            </div>
          </article>
        </div>
      </div>
      <SiteFooter />
    </>
  );
}
