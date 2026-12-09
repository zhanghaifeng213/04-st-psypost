import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Social Psychology - PsyPost",
  description: "The latest news about social psychology research",
};

export default function SocialPsychologyPage() {
  return (
    <>
      <CategoryHero
        title="Social Psychology"
        description="The latest news about social psychology research"
      />
      <PostGrid />
    </>
  );
}
