// Cloudflare Pages Function: catch-all for every request path.
//
// The site's _redirects file rewrites any top-level path like /some-slug
// or /some-slug.html to /articles/some-slug.html with a 200 status,
// unconditionally -- it has no way to check whether that article actually
// exists. That meant a bad or mistyped link (e.g. /this-does-not-exist)
// was silently rewritten to a missing file and Cloudflare's SPA-style
// fallback served the homepage with a 200 instead of a real 404.
//
// This Function runs before _redirects and does the existence check
// _redirects can't: known top-level files, /articles/*, /tools/*, and
// /api/* (handled by its own Function) are passed straight through to
// static asset resolution. /chat and bare article slugs are rewritten
// to their literal asset path. Fetching any .html path through
// ASSETS.fetch triggers Cloudflare's own extensionless-URL redirect
// (e.g. /articles/psalm-29.html -> 308 -> /articles/psalm-29), which
// would turn the old invisible _redirects rewrite into a visible
// redirect the client can see -- so fetchAsset follows that one hop
// internally and returns the final content directly. A bare,
// extensionless path is checked against the real list of published
// article slugs; only a genuine match is rewritten through. Anything
// else -- a bad slug, a bad .html link, any other unknown path -- gets
// the site's styled 404.html back with a real 404 status.
//
// Root-level files (depth-1 paths like /sitemap.xml or /robots.txt) can't
// be reached through env.ASSETS.fetch() from inside this catch-all Function
// -- Cloudflare's static asset resolution 404s on them even though the
// files exist in the deploy output and are served fine at any deeper path
// (e.g. /articles/*). Rather than depend on that, ROOT_FILES below answers
// those two paths directly from content mirrored at build time from the
// repo's root robots.txt/sitemap.xml, bypassing ASSETS.fetch entirely.

import ARTICLE_SLUGS from "../articles-data.json";
import { ROOT_FILES } from "./_root-files.js";

const SLUGS = new Set(ARTICLE_SLUGS.articles.map((a) => a.slug));

const PASSTHROUGH_PREFIXES = ["/articles/", "/tools/", "/api/", "/assets/", "/pastors-planner-2027/", "/anxiety-workbook/", "/fasting-book/", "/topics/", "/classics/"];
const PASSTHROUGH_EXACT = new Set([
  "/",
  "/articles-data.json",
  "/article-template.html",
  "/404.html",
  "/_headers",
  "/_redirects",
  "/favicon.ico",
]);

// Hub pages (built by scripts/build_pages.py into pages/). Root-level assets
// can't be fetched from this Function, so these paths map to pages/*.html.
const HUB_PAGES = ["home", "counseling", "contact", "partner", "privacy", "terms", "cookies", "refunds", "marriage-checkin", "printables",
  "anxiety-printable", "psalm-51-printable", "praying-the-psalms-printable", "psalm-73-printable", "philippians-3-printable",
  "fasting-printable", "free-library"];

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const path = url.pathname;

  // One host: https://www.wordandhope.com. Every other hostname that reaches
  // this site (old articles./sermons. subdomains, the bare apex, and the
  // production *.pages.dev address) gets a permanent redirect to the same
  // path on www, so search engines see a single copy of every page. Branch
  // preview hosts (<branch>.wordandhope-articles.pages.dev) are left alone.
  const REDIRECT_HOSTS = new Set([
    "articles.wordandhope.com",
    "sermons.wordandhope.com",
    "wordandhope.com",
    "wordandhope-articles.pages.dev",
  ]);
  if (REDIRECT_HOSTS.has(url.hostname)) {
    return Response.redirect("https://www.wordandhope.com" + path + url.search, 301);
  }
  // /articles/<slug>.html is the file's internal location. The public address
  // (and the canonical tag) is /<slug>.html, so send the long form there.
  const internal = path.match(/^\/articles\/([^/]+?)(\.html)?$/);
  if (internal && SLUGS.has(internal[1])) {
    return Response.redirect(`${url.origin}/${internal[1]}.html${url.search}`, 301);
  }
  if (path === "/library/") return Response.redirect(url.origin + "/library" + url.search, 301);
  if (path === "/pastors-planner-2027") return Response.redirect(url.origin + "/pastors-planner-2027/" + url.search, 301);
  if (path === "/anxiety-workbook") return Response.redirect(url.origin + "/anxiety-workbook/" + url.search, 301);
  if (["/classics", "/classics/confessions", "/classics/confessions/a-restless-heart", "/classics/confessions/the-boy-who-prayed-not-to-be-beaten", "/classics/confessions/smoke-and-wind"].includes(path)) return Response.redirect(url.origin + path + "/" + url.search, 301);
  if (path === "/fasting-book") return Response.redirect(url.origin + "/fasting-book/" + url.search, 301);

  if (Object.hasOwn(ROOT_FILES, path)) {
    const file = ROOT_FILES[path];
    return new Response(file.body, {
      status: 200,
      headers: { "content-type": file.contentType },
    });
  }

  const hub = path.match(/^\/([a-z0-9-]+)(\.html)?$/);
  if (hub && HUB_PAGES.includes(hub[1])) {
    return fetchAsset(env, request, `/pages/${hub[1]}.html`);
  }

  // The root is the new home page. The full article library (index.html)
  // moves to /library; the old root address served the library directly.
  if (path === "/") {
    return fetchAsset(env, request, "/pages/home.html");
  }
  if (path === "/library" || path === "/library/") {
    return fetchAsset(env, request, "/");
  }

  if (path === "/vocabula-fidei" || path === "/vocabula-fidei.html" || path === "/vocabula-fidei/") {
    return fetchAsset(env, request, "/tools/vocabula-fidei.html");
  }

  // Private travel map. Unlinked and noindex on purpose: keep it out of the sitemap.
  if (path === "/countries" || path === "/countries.html" || path === "/countries/") {
    return fetchAsset(env, request, "/tools/countries.html");
  }

  if (path === "/chat") {
    return fetchAsset(env, request, "/tools/chat.html");
  }

  if (path.startsWith("/api/")) {
    return env.ASSETS.fetch(request);
  }

  if (
    PASSTHROUGH_EXACT.has(path) ||
    PASSTHROUGH_PREFIXES.some((prefix) => path.startsWith(prefix))
  ) {
    return fetchAsset(env, request, path);
  }

  // A bare top-level slug, with or without .html -- the only shape the
  // article catch-all rules in _redirects rewrite. With .html it is served;
  // without, it redirects (see below).
  const slugMatch = path.match(/^\/([^/]+?)(\.html)?$/);
  const slug = slugMatch ? slugMatch[1] : null;

  if (slug && SLUGS.has(slug)) {
    // One address per article: /slug.html. It matches the canonical tag, the
    // sitemap, and every internal link. The extensionless form is a permanent
    // redirect so search engines never see two copies of the same page.
    if (!slugMatch[2]) {
      return Response.redirect(`${url.origin}/${slug}.html${url.search}`, 301);
    }
    return fetchAsset(env, request, `/articles/${slug}.html`);
  }

  const page = await fetchAsset(env, request, "/404.html");
  return new Response(page.body, {
    status: 404,
    headers: page.headers,
  });
}

// Fetches assetPath through the ASSETS binding, following one internal
// redirect hop (Cloudflare's extensionless-URL normalization for .html
// paths) so the client sees the final content directly, never the hop.
async function fetchAsset(env, request, assetPath) {
  const target = new URL(assetPath, request.url);
  const first = await env.ASSETS.fetch(new Request(target.toString(), request));
  if (first.status >= 300 && first.status < 400 && first.headers.has("location")) {
    const redirected = new URL(first.headers.get("location"), request.url);
    return env.ASSETS.fetch(new Request(redirected.toString(), request));
  }
  return first;
}
