# Rovira Property Management Orlando

Static rebuild of [rovirapmorlando.com](https://www.rovirapmorlando.com) so the site can leave Property Manager Websites (PMW). Published files are in `site/`. Internal links are relative, so the same files work at `https://crrelabs.github.io/rovira-pm-orlando-site/` and, later, on the real domain.

There is no `CNAME` file. DNS is unchanged.

## Preview

GitHub Pages project URL: `https://crrelabs.github.io/rovira-pm-orlando-site/`

Canonical tags and `sitemap.xml` use `https://www.rovirapmorlando.com` with a trailing slash on every directory page URL, matching the GitHub Pages 200 response.

`.github/workflows/pages.yml` publishes `site/` when `main` is updated.

Local check:

```bash
python3 -m http.server 8765 --directory site
```

## Rebuild

```bash
pip install beautifulsoup4 lxml pillow playwright
python3 scripts/mirror_site.py
python3 scripts/fix_site.py
```

## What moved

| Area | What the rebuild does |
| --- | --- |
| Pages | Static HTML for every public sitemap URL, plus blog pagination and the author archive. `/pw-test` is omitted. |
| Brand | Orlando phone `(407) 483-4444` and office `4700 Millenia Blvd Ste 500, Orlando, FL 32839`. |
| Rentals | `/orlando-homes-for-rent` embeds the RentEngine listings widget. |
| Reviews | Google review widgets are static black cards with gold stars. |
| Forms | POST to `https://formsubmit.co/ajax/carlos@rovirapm.com` with distinct subjects prefixed `Rovira PM Orlando Website Inquiry -`. |
| Analytics | GA4 `G-6S3J1YM1YL` on every page. `forms.js` fires `generate_lead`, `click_to_call`, `email_click`, `apply_online_click`, and `lead_cta_click`. |
| Maintenance | Property Meld is not linked. The maintenance request button opens the Buildium resident maintenance form. |
| Footer | `Website by CRRE Labs LLC` linking to `https://crrelabs.com/`. |

## Before DNS cutover

Do not add a `CNAME` file until the domain change is approved.
