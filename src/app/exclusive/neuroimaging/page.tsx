import type { Metadata } from "next";
import { CategoryHero } from "@/components/sites/psypost/CategoryHero";
import { PostGrid } from "@/components/sites/psypost/PostGrid";

export const metadata: Metadata = {
  title: "Neuroscience - PsyPost",
  description: "The latest news about neuroscience and neuroimaging research",
};

export default function NeurosciencePage() {
  return (
    <>
      <CategoryHero
        title="Neuroscience"
        description="The latest news about neuroscience and neuroimaging research"
      />
      <PostGrid />
    </>
  );
}
