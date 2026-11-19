/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: 'standalone',
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  // No `rewrites()` for /api/*. The route handler src/app/api/[...path]/route.ts
  // is the proxy: it adds the /v1 prefix and the API key on the server. A rewrite
  // runs BEFORE that route in Next.js, so it would bypass it: calls would reach the
  // backend without /v1 (404) and without the key.
};

module.exports = nextConfig;
