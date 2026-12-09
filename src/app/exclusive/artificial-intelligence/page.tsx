import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Artificial Intelligence - PsyPost",
  description: "The latest news about artificial intelligence research",
};

export default function ArtificialIntelligencePage() {
  return (
    <>
      <CategoryHero
        title="Artificial Intelligence"
        description="The latest news about artificial intelligence research"
      />
      <PostGrid />
    </>
  );
}
