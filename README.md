# amchagas.github.io

Source of [amchagas.github.io](https://amchagas.github.io), the personal site of André Maia Chagas:
neuroscience, open science and open-source scientific hardware, and the company
[Prisma Science](https://www.prismascience.net). The site is in English, with a Portuguese
version under [/pt/](https://amchagas.github.io/pt/).

It is plain HTML and CSS with no framework. The only generated part is the publication
list, which a short Python script writes into the pages.

## Layout

```
site/                    the published site
  index.html             home (English)
  publications/ prisma/ cv/
  pt/                    the same pages in Portuguese
  assets/site.css        all styles
  assets/fonts/          Atkinson Hyperlegible Next (SIL OFL 1.1)
  images/                photo, Prisma logo, favicon
data/publications.toml   the publication list
scripts/publications.py  writes the list into the pages
.github/workflows/       deploys site/ to GitHub Pages
```

## Preview locally

You need [uv](https://docs.astral.sh/uv/).

```sh
uv run --no-project python -m http.server -d site 8000
```

Then open http://localhost:8000.

## Update the publications

```sh
uv run scripts/publications.py add 10.1234/example.doi   # add a paper by DOI
uv run scripts/publications.py add --featured 10.1234/x  # ...and show it on the home page
uv run scripts/publications.py check                     # list ORCID works not in the file yet
uv run scripts/publications.py build                     # write the list into the pages
```

Entries without a DOI (conference abstracts, for example) go into `data/publications.toml`
by hand; the top of that file explains the fields. The deploy workflow runs `build` too,
so the live site always matches the data file.

## Edit a page

Every page exists twice, in `site/` and in `site/pt/`. Make the same change in both.

## Deploy

Pushing to `master` runs `.github/workflows/pages.yml`, which publishes `site/`.
In the repository settings, under Pages, the source must be "GitHub Actions".

## Licences

- Text: [CC BY 4.0](LICENSES/CC-BY-4.0.txt)
- Code (`scripts/`, `site/assets/site.css`, the workflow): [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt)
- Font: [SIL Open Font License 1.1](LICENSES/OFL-1.1.txt), © The Atkinson Hyperlegible Next Project Authors
- The photos and the Prisma Science logo are not covered by these licences; all rights reserved.
