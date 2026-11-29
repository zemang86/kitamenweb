import type { NextConfig } from "next";
import createMDX from "@next/mdx";

const nextConfig: NextConfig = {
  // Allow MDX files to be imported as components / collections.
  pageExtensions: ["ts", "tsx", "js", "jsx", "md", "mdx"],
  // Dev only: let phones and other machines on the local network use `next dev` (http://<this
  // machine's LAN IP>:3000). Without it Next 16 blocks its dev scripts and the HMR socket for any
  // origin but localhost, so the page loads as bare HTML and never hydrates. Private ranges only;
  // no effect on `next build` / production.
  allowedDevOrigins: ["192.168.*.*", "10.*.*.*", "172.16.*.*", "*.local"],
};

const withMDX = createMDX({
  options: {
    // String form is required so Turbopack can serialize the plugin (Next 16).
    remarkPlugins: ["remark-gfm"],
    rehypePlugins: [],
  },
});

export default withMDX(nextConfig);
