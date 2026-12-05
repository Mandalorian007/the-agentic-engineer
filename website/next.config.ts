import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async redirects() {
    return [
      // /approach and /services were hire-me pages under earlier positioning.
      // /speaking (talks and workshops) is the single one now, so both shapes
      // point there rather than 404ing on links already in the wild.
      {
        source: '/approach',
        destination: '/speaking',
        permanent: true,
      },
      {
        source: '/services',
        destination: '/speaking',
        permanent: true,
      },
      // The newsletter (and its /issues archive, briefly /notes) is gone.
      // Send old links, including ones sitting in inboxes, to the blog.
      ...['/issues', '/issues/:slug', '/notes', '/notes/:slug', '/subscribe'].map(
        (source) => ({ source, destination: '/blog', permanent: true }),
      ),
    ];
  },
};

export default nextConfig;
