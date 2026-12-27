# Phase 3 — Content and SEO notes

## Included in the Streamlit application
- Eight educational articles with unique titles and summaries.
- Worked examples, equations, assumptions and limitations.
- Related quantity links from each article to the formula library.
- An Educational Articles section in the Streamlit navigation.
- A general browser-tab title for the application.

## Streamlit SEO limitations
Streamlit Community Cloud does not provide normal per-route control over the HTML `<head>` and does not automatically serve arbitrary project files from the domain root. Therefore:
- Per-article HTML `<title>` and `<meta name="description">` tags cannot be reliably set by this app code.
- `seo/sitemap.xml` and `seo/robots.txt` are prepared assets, but they are not automatically available at `https://myunit.streamlit.app/sitemap.xml` or `/robots.txt`.
- Search Console verification and sitemap submission should be completed when the website is hosted on a platform that supports root-level files or DNS verification for your own domain.

## When you connect your own domain
1. Use a host that lets you serve static files at the domain root.
2. Replace `YOUR-DOMAIN.example` in `seo/robots.txt` with your real HTTPS domain.
3. Regenerate `seo/sitemap.xml` so every `<loc>` uses the final canonical domain. Include only successful, indexable pages.
4. Publish `robots.txt` at `https://YOUR-DOMAIN/robots.txt`.
5. Publish `sitemap.xml` at `https://YOUR-DOMAIN/sitemap.xml`.
6. Open Google Search Console: https://search.google.com/search-console
7. Add a Domain property and verify it with the DNS TXT record supplied by Google. A URL-prefix property and another supported verification method is an alternative.
8. In Search Console, open **Sitemaps** and submit `sitemap.xml`.
9. Use **URL Inspection** for key articles and monitor **Pages / Indexing** for crawl or indexing errors.

## Page titles and descriptions
Each article has a unique visible `title` and `description` in `content/articles.json`. These are content fields, not yet individual HTML metadata tags. Once moved to a platform with per-route HTML generation, map each article title to `<title>` and its description to `<meta name="description">`. Keep titles accurate and descriptions concise; avoid keyword stuffing.

## Content quality
Review equations and assumptions against authoritative references before publishing. Add original diagrams, worked examples, source references and author/reviewer information where appropriate. Do not claim professional certification or code compliance unless substantiated.
