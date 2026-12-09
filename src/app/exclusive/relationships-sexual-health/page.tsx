import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Relationship Research - PsyPost",
  description: "The latest news about relationships and sexual health research",
};

export default function RelationshipsPage() {
  return (
    <>
      <CategoryHero
        title="Relationship Research"
        description="The latest news about relationships and sexual health research"
      />
      <PostGrid />
    </>
  );
}
