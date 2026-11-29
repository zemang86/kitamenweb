import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { PageHeader } from "@/components/PageHeader";
import { WorksGrid } from "@/components/works/WorksGrid";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { allMatches } from "@/lib/match-cards";

const worksDescription =
  "Featured esports campaigns and activations by KITAMEN. Built by leaders, trusted by giants.";

export const metadata: Metadata = pageMeta({
  title: "Works",
  description: worksDescription,
  path: "/projects",
});

export default function ProjectsPage() {
  return (
    <>
      <PageHeader path="Works" title="Featured Works" lede="Built by leaders, trusted by giants." meta={`${allMatches.length} on record`} />

      {/* the same light band and match cards as "Selected work" on the homepage, here with all six */}
      <section aria-label="All works" data-ground="light" className="px-6 py-10 md:px-10 md:py-16">
        <div className="mx-auto max-w-[1600px]">
          <WorksGrid works={allMatches} />
        </div>
      </section>

      <EnquiryCTA
        service="works"
        page="/projects"
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
