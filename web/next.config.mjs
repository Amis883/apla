// Production: static export (web/out) that scripts/publish.mjs copies to ../public,
// where FastAPI (locally) and Vercel serve it. Development: `npm run dev` on :3000
// forwards /api to the Python backend on :8000.
const isDev = process.env.NODE_ENV === "development";

/** @type {import('next').NextConfig} */
const nextConfig = isDev
  ? {
      async rewrites() {
        return [{ source: "/api/:path*", destination: "http://127.0.0.1:8000/api/:path*" }];
      },
    }
  : { output: "export", images: { unoptimized: true } };

export default nextConfig;
