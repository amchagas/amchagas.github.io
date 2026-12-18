# amchagas.github.io

Andre Maia Chagas's personal site, served at https://amchagas.github.io. It is aimed at an
academic audience and also presents Prisma Science, his company. Current work is in `tasks/website.md`.

## Structure

- `site/` is the whole published site: plain HTML and CSS, no framework, no build step
  except the publication lists. English is the base language at the root; Portuguese (pt-BR)
  mirrors every page under `site/pt/`. Pages: home, `publications/`, `prisma/`, `cv/`.
- Every page exists in both languages. A change to one must be made to the other: the
  header nav, the language switch, the title block, `hreflang` links and `site/sitemap.xml`.
- `site/assets/site.css` holds all styles. `site/assets/fonts/` holds the self-hosted
  Atkinson Hyperlegible Next font (OFL). Keep the site free of external fonts and CDNs;
  the only third-party script is Plausible.
- `site/about/` only redirects the old `/about/` address to `/`.

## Publications

- `data/publications.toml` is the source. `uv run scripts/publications.py build` writes it
  into `site/index.html`, `site/publications/index.html` and their `site/pt/` copies,
  between `<!-- BEGIN … -->` and `<!-- END … -->` markers. Never edit inside the markers by hand.
- `uv run scripts/publications.py add DOI` appends an entry from Crossref (fast) or doi.org
  (slow, for Zenodo/OSF DataCite DOIs). `check` lists ORCID works not in the file or its `ignore_dois`.
- The deploy workflow runs `build` before publishing, so the live lists always match the data file.
- Sources: Google Scholar https://scholar.google.com/citations?user=CGSly_wAAAAJ is the most
  complete; ORCID 0000-0003-2609-3017 misses several papers.

## Facts

- Public contact email: info@prismascience.net (Prisma's). Do not publish a personal address.
- Social links: GitHub amchagas, Bluesky iamchagas.bsky.social, Mastodon @amchagas@neuromatch.social
  (`rel="me"`), Instagram @amchagas, LinkedIn amaiachagas; Prisma: prismascience.net, Instagram @prismascience.
- Analytics: Plausible, with the site-specific snippet from the Plausible dashboard
  (`plausible.io/js/pa-….js` plus a `plausible.init()` block) just before `</head>` on every
  page except 404 and the redirect. Copy it from an existing page when adding one.
- Deploy: `.github/workflows/pages.yml` on push to `master`; the Pages source must be "GitHub Actions".
- Preview locally: `uv run --no-project python -m http.server -d site 8000`, then open http://localhost:8000.
- Licences: text CC-BY-4.0, code GPL-3.0-or-later, font OFL-1.1; photos and the Prisma logo are not licensed.

## Design

Each page is laid out like a sheet from a technical drawing: the hero has a "title block"
(a ruled grid with the photo, page name, place, contact, ORCID, licence, date and language).
That block is the one distinctive element; keep the rest plain. Palette: paper #f5f7f7,
ink #1b2a41, rules #c5d0d4, links #0b7a6b, muted text #4a5568. Left-aligned, no cards,
no all-caps labels.
