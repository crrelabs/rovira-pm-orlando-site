# SEO Log

## Week 1 baseline audit (2026-12-23)

Site: https://www.rovirapmorlando.com/

### GA4 (Dec 16-23, launched Dec 22)

- Sessions: 11
- Users: 11
- Pageviews: 30
- Engagement rate: 45.5%
- Leads: 0 key events / lead clicks so far (tracking launched Dec 22)

### Google Search Console

7-day window:

- Clicks: 16
- Impressions: 552
- CTR: 2.90%
- Average position: 27.8

Prior 7-day window:

- Clicks: 14
- Impressions: 1,153
- CTR: 1.21%
- Average position: 34.8

28-day window:

- Clicks: 63
- Impressions: 4,332
- CTR: 1.45%
- Average position: 37.2

Sitemap: 168 URLs submitted Dec 23, 0 errors.

GSC 404: 1 URL fixed in this Week 1 release.

High-impression, low-CTR pages used for on-page work:

- Kissimmee property management: 1,056 impressions, 1 click, 0.09% CTR, position 44.9
- Apopka property management: 159 impressions, 0 clicks; 135 impressions on "apopka property management"
- Oviedo property management: 182 impressions, 1 click; 120 impressions on "oviedo property management"
- Mastering Noise and Neighbor Disputes: 432 impressions, 1 click, position 12.0

### Changes in this release

1. Added a static redirect at `/blog/c79ef453-4d37-4ca6-8d09-65b26d285cef/master-lease-management-orlando-owners-essential-guide/` to `/blog/-master-lease-management-orlando-owners-essential-guide`. The page uses a meta refresh, canonical tag, `window.location.replace`, and a visible fallback link. The redirect URL was not added to `sitemap.xml`.
2. Confirmed canonical tags on public HTML pages against `site/sitemap.xml`. Added the new blog post canonical. Pointed `/index/` at the homepage canonical. The 404 template is noindex and is not a sitemap URL.
3. Added homepage JSON-LD for RealEstateAgent, Organization, and WebSite using the published NAP: Rovira Property Management, (407) 483-4444, info@rovirapm.com, https://www.rovirapmorlando.com/, 4700 Millenia Blvd Ste 500, Orlando, FL 32839, and the Orlando and Central Florida service area.
4. Updated titles, meta descriptions, and in-content links to `/pricing` (Free Rental Analysis) and `/contact` on the homepage, Orlando, Kissimmee, Apopka, Oviedo, the noise-dispute article, and the blog index. Fixed the homepage description typo and the Orlando "Orlando  property" double space.
5. Published `site/blog/2027-central-florida-landlord-playbook-orlando-kissimmee-apopka/index.html`, listed it first on the blog index, and added the URL to `sitemap.xml`.
6. Created this SEO log.

### Competitor takeaways

- Alenley: flat-fee positioning and an instant rent analysis hero make the first owner action obvious.
- TrustHome: a tiered pricing matrix helps owners compare service levels before they call.
- Evernest: trust counters (homes managed, years in market, review volume) give search visitors a quick proof point.

### Next-week priorities

1. Recheck GSC for the repaired 404 and confirm the destination URL is the indexed canonical.
2. Watch Kissimmee, Apopka, and Oviedo CTR after the new titles and descriptions are recrawled.
3. Measure whether the noise-dispute article moves from position 12 toward page 1 after the title and snippet update.
4. Confirm GA4 lead events after a full week of tracking, then compare form, call, and email clicks.
5. Review competitor pricing and rent-analysis presentation again before the next content update.
6. Publish the next weekly landlord article and keep internal links pointed at pricing and contact.

## Week 2 audit (2026-12-30)

Reporting windows: current Dec 23-29, 2026; prior Dec 16-22, 2026; 28 days Dec 2-29, 2026. Search Console includes fresh, preliminary data. GA4 tracking started Dec 22, so the prior GA4 window contains only Dec 22.

### GA4

| Metric | Current | Prior | 28 days |
| --- | --- | --- | --- |
| Sessions | 112 | 9 | 121 |
| Users | 111 | 9 | 120 |
| Organic Search sessions | 10 | 0 | 10 |
| Pageviews | 123 | 28 | 151 |
| Engagement rate | 23.2% | 55.6% | 25.6% |

Leads, current vs prior: generate_lead 0 vs 0; click_to_call 1 vs 0; email_click 0 vs 0; apply_online_click 0 vs 0; lead_cta_click 4 vs 0.
- click_to_call: 1 on /maintenance/, google / organic.
- lead_cta_click: 2 direct and 1 organic on /; 1 organic on /orlando-property-management/.
- form_name is sent by forms.js but is not registered as a GA4 custom dimension.
- Direct traffic was 102 of 112 sessions. Visitors came from the United States (49 sessions), China (29), United Kingdom (7), and other countries.

### Google Search Console

| Window | Clicks | Impressions | CTR | Average position |
| --- | --- | --- | --- | --- |
| Current | 6 | 822 | 0.73% | 36.4 |
| Prior | 16 | 547 | 2.93% | 27.6 |
| 28 days | 54 | 3,921 | 1.38% | 36.1 |
| Previous 28 days (Nov 4-Dec 1) | 67 | 4,133 | 1.62% | 35.6 |

Top current queries by impressions: orlando property management (74, position 45.8), apopka property management (37, 29.8), kissimmee property management (28, 50.3), orlando property manager (27, 47.1), property management kissimmee (20, 45.3), rovira property management (19, 4 clicks, 3.7).

High-impression, low-CTR pages, current week: / (240 impressions, 2 clicks), /kissimmee-property-management (228, 0), noise-dispute article (56, 0), /apopka-property-management (44, 0), /sanford-property-management (35, 0), three-types-of-property-management article (34, 0), /winter-garden-property-management (28, 0), /oviedo-property-management (18, 0).

Indexing: sitemap had 169 URLs, 0 errors, 0 warnings. Homepage and Week 1 post are indexed. The old non-slash Kissimmee and Apopka URLs are indexed; their trailing-slash versions were last crawled Dec 22 and show "Crawled - currently not indexed". Oviedo, Sanford, and Winter Garden trailing-slash URLs are recorded as alternates of the old non-slash URLs. Both the repaired old master-lease URL and its destination, in their non-slash forms, remain indexed; the destination is indexed under its own non-slash URL. Search Console access provides URL Inspection samples, not a sitewide coverage report.

Crawl: 169/169 sitemap URLs returned 200; all 210 crawled URLs and assets returned 200 with no broken internal links. Canonicals match the sitemap. Eight blog posts had invalid JSON-LD. Legacy 404s found through GA4 are redirected in this release. Mobile check at 390px: no horizontal page scrolling; the black phone number on the dark red top bar has low contrast; the noise-dispute article threw a JavaScript error because an inline script used $ without loading jQuery.

### Changes in this release

1. Expanded `/kissimmee-property-management/`, `/apopka-property-management/`, and `/oviedo-property-management/` with county-specific owner guidance, 4 visible FAQs each, matching FAQPage JSON-LD, and Service JSON-LD that references the homepage RealEstateAgent. Week 1 titles and meta descriptions on those three pages were left unchanged. Kissimmee copy cites the Osceola County Property Appraiser and the Osceola County Tax Collector tourist development tax guidance verified on December 30, 2026: 6% of the total rental amount for short-term rentals of less than 180 days, with the person receiving the rent responsible for remitting it. Apopka copy cites the Orange County Property Appraiser and the Orange County Comptroller tourist development tax site, without stating a tax rate. Oviedo copy cites the Seminole County Property Appraiser and mentions Seminole County Tax Collector tourist development tax only in general terms. Florida Statutes 196.061 and 83.425 were cited only after verification on the official Florida Legislature site. The new copy does not state that Rovira manages short-term rentals.
2. Added noindex static redirects for `/rentals/` to `/orlando-homes-for-rent/`, `/faq/` to `/owner-faq/`, `/resources/index.html` to `/blog/`, and `/resources/pricing/` to `/pricing/`. Each redirect uses the same meta refresh, canonical, `window.location.replace`, phone number, GA4 tag, and forms.js pattern as the existing master-lease redirect, plus a noindex robots tag. The redirect URLs were not added to `sitemap.xml`.
3. Repaired invalid JSON-LD on eight blog posts and pointed `mainEntityOfPage` to each page canonical. Article content was preserved.
4. Updated titles and meta descriptions on `/sanford-property-management/`, `/winter-garden-property-management/`, `/pricing/`, `/blog/understanding-the-three-main-types-of-property-management/`, and `/blog/pets-in-rentals-should-landlords-consider-them/`. Matching Open Graph and Twitter tags were updated where those pages already duplicated the changed title or description. The client-review post kept the title "Rovira Property Management - Client Review" and received a tighter description based on the review page content.
5. Added internal links: homepage and Orlando pages to Kissimmee, Apopka, and Oviedo; pricing to Sanford, Winter Garden, and the new post; the three-types article to Kissimmee, Apopka, and pricing; the pets article to tenant screening, Oviedo, and pricing; Sanford to Oviedo; Winter Garden to Apopka; an earlier Free Rental Analysis link on the noise-dispute article; and links to the new post from the 2027 playbook and `/owners/`.
6. Guarded the inline Tipue search script so it waits for DOMContentLoaded and runs only when jQuery and Tipue search are available. The same identical script appeared on 163 pages, including the noise-dispute article, so the same guard was applied on those pages. Changed the dark-red top-bar phone link to white in `site/css/mirror.css` without changing the number.
7. Published `/blog/how-to-rent-out-your-house-in-orlando/` as a step-by-step guide dated December 30, 2026, listed it first on the blog index, and added `https://www.rovirapmorlando.com/blog/how-to-rent-out-your-house-in-orlando/` to `sitemap.xml`. The sitemap now has 170 URLs and does not use lastmod. The new post keeps one H1; the duplicate heading from the Week 1 template was omitted.
8. Appended this Week 2 log entry. Deployment and sitemap submission are not claimed in this release.

### Competitor takeaways

- Nadlan Management (Miami): separates owners, lenders, renters, and current residents on the homepage, offers distinct pages for condo rentals and switching managers, publishes local rent reports, and answers common contract questions in a side-by-side table.
- 24PropertyManagement.com (Orlando): puts a two-step rental analysis at the top, starting with the property address and then asking for contact details, and states what happens next.
- Roofstock (national; mynd.co now shows Roofstock): offers free investor tools such as rental return, cap rate, and eviction calculators that lead owners toward management.

Proposed upgrades (not built):
1. Add an address-first, two-step Free Rental Analysis block to both homepages (inspired by 24PropertyManagement.com). On a 390px mobile screen, both homepages show the first Free Rental Analysis link about 2,000px down. Expected impact: more rental analysis submissions.
2. Create a "Switching Property Managers" page and a dedicated condo-owner section explaining the handover process (inspired by Nadlan Management). Expected impact: capture owners who are comparing managers and already have a rental.
3. Add a self-managing vs. professional management cost calculator to the pricing pages (inspired by Roofstock's investor calculators). Expected impact: turn readers of the cost-comparison content into owner leads.

### Next-week priorities

1. Recheck indexing and rankings for Kissimmee, Apopka, and Oviedo after the county-specific expansions.
2. Confirm Google moves remaining canonicals to trailing-slash URLs and drops the old master-lease URL.
3. Monitor the new rent-your-house article and the queries about renting a home in Orlando.
4. Consider registering form_name as a GA4 event-scoped custom dimension; investigate why organic growth has not produced form submissions and why Orlando search clicks fell.
5. Continue fixing duplicate H1s on older blog posts and review mismatched Miami content on Orlando pages.
