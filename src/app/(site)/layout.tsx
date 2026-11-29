import { Navigation } from "@/components/Navigation";
import { Footer } from "@/components/Footer";
import { ExperienceProvider } from "@/components/experience/ExperienceProvider";
import { BootOverlay } from "@/components/boot/BootOverlay";
import { Stingers } from "@/components/stinger/Stingers";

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
      {/* section entrances + the NEXT / ON AIR bar, for any page that tags sections with data-stinger */}
      <Stingers />
    </ExperienceProvider>
  );
}
