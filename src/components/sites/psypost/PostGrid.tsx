"use client";

import { useCallback, useState } from "react";
import { POSTS_PAGE_1, POSTS_PAGE_2 } from "@/data/psypost";
import { PostCard } from "./PostCard";

export function PostGrid() {
  const [posts, setPosts] = useState(POSTS_PAGE_1);
  const [loading, setLoading] = useState(false);
  const [loaded, setLoaded] = useState(false);

  const handleLoadMore = useCallback(() => {
    if (loading || loaded) return;
    setLoading(true);
    setTimeout(() => {
      setPosts((prev) => [...prev, ...POSTS_PAGE_2]);
      setLoading(false);
      setLoaded(true);
    }, 600);
  }, [loading, loaded]);

  return (
    <div className="jeg_content">
      <div className="container">
        <div className="jeg_block_container">
          <div className="jeg_posts">
            {posts.map((post) => (
              <PostCard key={post.href} post={post} />
            ))}
          </div>
          {!loaded && (
            <div className="jeg_block_navigation">
              <div className="jeg_block_loadmore">
                <a
                  href="#"
                  className={loading ? "loading" : ""}
                  onClick={(e) => {
                    e.preventDefault();
                    handleLoadMore();
                  }}
                >
                  {loading ? "LOADING..." : "LOAD MORE"}
                </a>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
