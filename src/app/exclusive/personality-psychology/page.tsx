import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Personality Psychology - PsyPost",
  description: "The latest news about personality psychology research",
};

export default function PersonalityPsychologyPage() {
  return (
    <>
      <CategoryHero
        title="Personality Psychology"
        description="The latest news about personality psychology research"
      />
      <PostGrid />
    </>
  );
}
