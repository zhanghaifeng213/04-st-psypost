import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Cognitive Science - PsyPost",
  description: "The latest news about cognitive science research",
};

export default function CognitiveSciencePage() {
  return (
    <>
      <CategoryHero
        title="Cognitive Science"
        description="The latest news about cognitive science research"
      />
      <PostGrid />
    </>
  );
}
