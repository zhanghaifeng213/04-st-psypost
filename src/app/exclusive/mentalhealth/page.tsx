import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Mental Health - PsyPost",
  description: "The latest news about mental health, psychiatry, and abnormal psychology research",
};

export default function MentalHealthPage() {
  return (
    <>
      <CategoryHero
        title="Mental Health"
        description="The latest news about mental health, psychiatry, and abnormal psychology research"
      />
      <PostGrid />
    </>
  );
}
