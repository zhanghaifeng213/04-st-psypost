import type { Metadata } from "next";
import Link from "next/link";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export const metadata: Metadata = {
  title: "About PsyPost",
  description: "About PsyPost - Psychology and neuroscience news website",
};

export default function AboutPage() {
  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>About PsyPost</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">About PsyPost</h1>
            <div className="jeg_post_content">
              <p>
                <strong>PsyPost</strong> is an independent science news
                publication dedicated to reporting the latest research on human
                behavior, cognition, and society. Founded in 2010, we cover
                peer-reviewed discoveries in psychology, psychiatry,
                neuroscience, sociology, and related fields.
              </p>
              <p>
                Our mission is to spread objective, reliable, and accessible
                information about behavioral and brain research. By reporting on
                a wide variety of important, interesting, and overlooked studies,
                PsyPost provides the general public, mental health professionals,
                and academic scholars with daily updates on the latest knowledge
                being uncovered by scientists.
              </p>
              <p>
                Our original reporting has been cited by some of the world's most
                prominent publications, including <em>Scientific American</em>,{" "}
                <em>The Economist</em>, <em>The New York Times</em>,{" "}
                <em>The Washington Post</em>, <em>Forbes</em>,{" "}
                <em>The Guardian</em>, <em>CBS News</em>, <em>Fox News</em>,{" "}
                <em>Business Insider</em>, <em>Newsweek</em>,{" "}
                <em>The Los Angeles Times</em>, <em>The Independent</em>,{" "}
                <em>The Telegraph</em>, <em>Popular Science</em>, and{" "}
                <em>Medical News Today</em>, among many others.
              </p>
              <h2>What Sets Us Apart</h2>
              <p>
                Many other science news publications rely on press releases sent
                out by universities and other research-focused organizations.
                There is nothing wrong with this per se – press releases serve as
                a valuable source of information for journalists and help to
                disseminate important research findings.
              </p>
              <p>
                But the reliance on press releases can also lead to a narrow
                scope of coverage. As a result, a wide range of important
                scientific studies, especially those conducted by lesser-known
                institutions, those in emerging fields, and those that examine
                controversial subjects, may go unnoticed or receive inadequate
                coverage.
              </p>
              <p>
                PsyPost, in contrast, takes a proactive approach by searching
                through scientific journals to uncover important and interesting
                research findings that may have been overlooked. This helps to
                counteract the potential bias that can arise from relying solely
                on press releases or a limited set of sources.
              </p>
              <p>
                In short, PsyPost takes a proactive approach by searching
                directly through scientific journals every day to uncover
                important research that may have been overlooked. Focusing on the
                primary literature allows us to:
              </p>
              <ul>
                <li>
                  <strong>Counteract PR bias</strong> by selecting studies based
                  on scientific merit rather than institutional marketing
                  budgets.
                </li>
                <li>
                  <strong>Uncover null results and incremental advancements,</strong>{" "}
                  which traditional media outlets often ignore despite their
                  fundamental role in the scientific process.
                </li>
                <li>
                  <strong>Delve deeper into methodology, results, and
                  limitations,</strong> providing more nuance and detail than
                  condensed press releases can offer.
                </li>
              </ul>
              <h2>Editorial Standards &amp; Process</h2>
              <p>
                PsyPost is committed to upholding the highest standards of
                accuracy, transparency, and factual integrity in all of our
                content:
              </p>
              <ul>
                <li>
                  <strong>Peer-Reviewed Sourcing:</strong> We primarily report on
                  research that has been published in legitimate, peer-reviewed
                  scientific journals or presented at reputable academic
                  conferences.
                </li>
                <li>
                  <strong>Primary &amp; Independent Expert Commentary:</strong>{" "}
                  We go beyond simply summarizing papers. Our journalists
                  routinely interview the study authors to gain deeper insight
                  into their findings, and we reach out to independent, outside
                  experts in the field to provide objective context and critical
                  commentary in our articles.
                </li>
                <li>
                  <strong>Rigorous Editorial Oversight:</strong> Our team
                  consists of experienced science journalists and academic
                  contributors with advanced backgrounds in psychology,
                  neuroscience, and medicine. Every article submitted by a
                  contributor undergoes thorough editing and fact-checking by our
                  Editor-in-Chief prior to publication.
                </li>
                <li>
                  <strong>Responsible Use of AI (Human-in-the-Loop):</strong>{" "}
                  While we utilize artificial intelligence tools to assist with
                  analyzing complex research papers and copyediting, we never
                  mass-produce automated content or allow AI to publish
                  unsupervised. Human journalists and our Editor-in-Chief are
                  actively involved throughout the entire editorial process to
                  ensure accuracy, nuance, and journalistic integrity.
                </li>
                <li>
                  <strong>No Sensationalism:</strong> We adhere to strict ethical
                  reporting guidelines, avoiding clickbait, emotional language,
                  and the misrepresentation of scientific data.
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
