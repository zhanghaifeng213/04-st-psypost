import { SiteHeader } from "@/components/sites/psypost/SiteHeader";
import { SiteFooter } from "@/components/sites/psypost/SiteFooter";

interface CategoryLayoutProps {
  children: React.ReactNode;
}

export default function CategoryLayout({ children }: CategoryLayoutProps) {
  return (
    <>
      <SiteHeader />
      {children}
      <SiteFooter />
    </>
  );
}
