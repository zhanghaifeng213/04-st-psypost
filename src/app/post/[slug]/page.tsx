import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { getPostBySlug, getAllPostSlugs } from "@/data/posts";
import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

interface PostPageProps {
  params: Promise<{ slug: string }>;
}

export async function generateMetadata({ params }: PostPageProps): Promise<Metadata> {
  const { slug } = await params;
  const post = getPostBySlug(slug);
  
  if (!post) {
    return { title: "Post Not Found" };
  }

  return {
    title: `${post.title} - PsyPost`,
    description: post.alt,
  };
}

export async function generateStaticParams() {
  const slugs = getAllPostSlugs();
  return slugs.map((slug) => ({ slug }));
}

export default async function PostPage({ params }: PostPageProps) {
  const { slug } = await params;
  const post = getPostBySlug(slug);

  if (!post) {
    notFound();
  }

  return (
    <>
      <SiteHeader />
      <div className="jeg_page_content">
        <div className="container">
          <div className="jeg_breadcrumb">
            <Link href="/">Home</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <Link href={post.categoryHref}>{post.category}</Link>
            <span className="jeg_breadcrumb_sep">›</span>
            <span>{post.title}</span>
          </div>
          <article className="jeg_single_post">
            <h1 className="jeg_post_title_single">{post.title}</h1>
            <div className="jeg_post_meta_single">
              <i className="fa fa-clock-o" aria-hidden="true" />{" "}
              <a href={post.dateHref}>{post.date}</a>
            </div>
            {post.image && (
              <div className="jeg_post_featured_image">
                <img
                  src={post.image}
                  alt={post.alt}
                  width={post.width}
                  height={post.height}
                />
              </div>
            )}
            <div className="jeg_post_content">
              <p>{post.alt}</p>
              <p>
                <em>
                  This is a placeholder for the full article content. The actual
                  article would contain detailed reporting on the research study,
                  including methodology, results, expert commentary, and
                  implications.
                </em>
              </p>
              <p>
                <Link href={post.href} target="_blank" rel="noopener noreferrer">
                  Read the full article on PsyPost →
                </Link>
              </p>
            </div>
          </article>
        </div>
      </div>
      <SiteFooter />
    </>
  );
}
