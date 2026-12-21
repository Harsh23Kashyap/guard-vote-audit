import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { defineConfig, type Plugin } from "vite";

// SITE_BASE is the path the host serves the site under; set it at deploy time.
// SITE_URL (absolute, ending in /) makes og:image, og:url, canonical and sitemap.xml absolute.
const siteUrl = (process.env.SITE_URL ?? "https://harsh-guard-vote-audit.dhruv249983.chatgpt.site/").replace(/\/?$/, "/");

function absoluteUrls(): Plugin {
  return {
    name: "absolute-urls",
    transformIndexHtml(html, ctx) {
      if (!siteUrl || !ctx.filename.endsWith("index.html")) return html;
      return html
        .replace('content="share.png"', `content="${siteUrl}share.png"`)
        .replace("</title>", `</title>\n  <link rel="canonical" href="${siteUrl}">\n  <meta property="og:url" content="${siteUrl}">`);
    },
    closeBundle() {
      if (!siteUrl) return;
      const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${siteUrl}</loc></url>\n</urlset>\n`;
      writeFileSync(resolve(__dirname, "dist/sitemap.xml"), xml);
    },
  };
}

export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [absoluteUrls()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
