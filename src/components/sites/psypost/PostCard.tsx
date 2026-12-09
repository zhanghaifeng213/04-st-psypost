import type { Post } from "@/data/psypost";

interface PostCardProps {
  post: Post;
}

export function PostCard({ post }: PostCardProps) {
  return (
    <div className="jeg_post">
      <div className="jeg_inner_post">
        <div className="jeg_thumb">
          <a href={post.href} aria-label={post.ariaLabel}>
            <div className="thumbnail-container">
              {post.image ? (
                <img
                  src={post.image}
                  alt={post.alt}
                  width={post.width}
                  height={post.height}
                  loading="lazy"
                />
              ) : null}
            </div>
          </a>
        </div>
        <div className="jeg_postblock_content">
          <div className="jeg_post_category">
            <span>
              <a href={post.categoryHref}>{post.category}</a>
            </span>
          </div>
          <h3 className="jeg_post_title">
            <a href={post.href}>{post.title}</a>
          </h3>
          <div className="jeg_post_meta">
            <div className="jeg_meta_date">
              <i className="fa fa-clock-o" aria-hidden="true" />{" "}
              <a href={post.dateHref}>{post.date}</a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
