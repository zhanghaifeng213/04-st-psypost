import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Drug Research - PsyPost",
  description: "The latest news about psychopharmacology and drug research",
};

export default function DrugsPage() {
  return (
    <>
      <CategoryHero
        title="Drug Research"
        description="The latest news about psychopharmacology and drug research"
      />
      <PostGrid />
    </>
  );
}
