import { POSTS_PAGE_1, POSTS_PAGE_2 } from "./psypost";

export const ALL_POSTS = [...POSTS_PAGE_1, ...POSTS_PAGE_2];

export function getPostBySlug(slug: string) {
  return ALL_POSTS.find((post) => {
    const postSlug = post.href.replace(/^https:\/\/www\.psypost\.org\//, "").replace(/\/$/, "");
    return postSlug === slug;
  });
}

export function getAllPostSlugs() {
  return ALL_POSTS.map((post) => {
    const slug = post.href.replace(/^https:\/\/www\.psypost\.org\//, "").replace(/\/$/, "");
    return slug;
  });
}
