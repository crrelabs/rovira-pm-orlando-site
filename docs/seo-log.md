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
