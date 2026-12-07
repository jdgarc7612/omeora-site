# omeora.com

Omeora’s public marketing website is generated static HTML. It is separate from the signed-in app at app.omeora.com (the biblestudyapp repository). GitHub Pages serves omeora.com from the root of main; merging is a live deployment.

```sh
python3 tools/build.py .
python3 tools/check_site.py
python3 -m http.server 8080
```

Edit HTML in `templates/`, route and SEO metadata in `tools/build.py`, styles in `assets/redesign/` and shared browser behavior in `assets/site.js`. Check in the generated pages. The real early access form and GA4 run on the canonical production origin only; local previews do not collect emails or analytics. All public guides work without JavaScript. Screenshots are WebP exports captured at phone width; Newsreader and Lato are served locally under the licenses in `assets/fonts/`.

## Release checklist

- Preserve the four existing guide URLs and the main homepage anchors. The four new feature guides are public static routes with self-referencing canonicals and real internal links. No URL migration is necessary. Sitemap timestamps reflect this release; update them when content meaningfully changes, not on every build.
- Before merging, review the plans, app claims, example screenshots and all Scripture translation and **audio/narration** rights. Confirm which regions and ages Omeora serves, the legal operator and support/privacy contact, actual email retention/deletion practices and processor agreements, with counsel as appropriate. Review the app separately: prayers, Nudges, journal entries and Ask Ora prompts may include sensitive information including religious beliefs. The public site changes do not establish app or legal compliance. Do not put these contents—or signup email addresses—in analytics.
- Confirm the production GA4 stream has unnecessary Enhanced Measurement events (including form interactions) off and that GA redaction, retention and advertising settings match the notice. Test analytics off, on and after withdrawal, including Global Privacy Control. This release uses explicit analytics opt-in rather than a timezone guess; GA4 counts may drop, so annotate the rollout before comparing traffic. Search Console does not need an analytics cookie.
- After the GitHub Pages deployment, confirm HTTPS, both hosts' production redirects, the original and new routes, sitemap and robots, genuine 404s, social previews and the signup flow with a test address authorized for production. Verify Search Console ownership, submit `https://omeora.com/sitemap.xml`, inspect the new URLs and track index coverage, clicks, impressions, and search queries by page. Check mobile performance in PageSpeed Insights and field Core Web Vitals once data is available.
- Do a manual WCAG 2.2 AA review (including a screen reader, keyboard-only operation, zoom/reflow and contrast) alongside automated checks before asserting conformance. Never claim SEO rankings or legal certification from this build alone.
- Content opportunities after launch: use Search Console query data to expand helpful original examples around the SOAP method, original-language word study, and verse memorization. Give each new guide a distinct reader question. Add a real editorial byline or reviewer only when verified, and develop links through existing church and ministry relationships rather than buying links.

References: [Google Search Central](https://developers.google.com/search/docs/fundamentals/seo-starter-guide), [Search Console sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [ICO cookie guidance](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guide-to-pecr/cookies-and-similar-technologies/), [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj), [FTC COPPA guidance](https://www.ftc.gov/business-guidance/resources/complying-coppa-frequently-asked-questions).
