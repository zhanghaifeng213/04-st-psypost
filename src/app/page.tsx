import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { PostGrid } from "@/components/sites/psypost/PostGrid";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

export default function Home() {
  return (
    <>
      <SiteHeader />
      <PostGrid />
      <SiteFooter />
    </>
  );
}
