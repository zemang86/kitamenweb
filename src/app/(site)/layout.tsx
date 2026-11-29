import { Navigation } from "@/components/Navigation";
import { Footer } from "@/components/Footer";
import { ExperienceProvider } from "@/components/experience/ExperienceProvider";
import { BootOverlay } from "@/components/boot/BootOverlay";

export default function SiteLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <ExperienceProvider>
      <BootOverlay />
      <Navigation />
      <main>{children}</main>
      <Footer />
    </ExperienceProvider>
  );
}
