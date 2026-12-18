# Rebuild amchagas.github.io as a bilingual static site

## Status

First version built on 2026-12-17 and pushed on 2026-12-18 (ceeedda). Its deploy failed
because of a GitHub bug (actions/deploy-pages#451: deploy runs before the artifact is listed).
The workflow was split into build and deploy jobs; that fix is not yet committed or deployed.

- Done: plain HTML/CSS site in `site/` (English at the root, Portuguese under `/pt/`):
  home, publications, Prisma Science and CV pages, a 404 page and a redirect from the old `/about/`.
  The Jekyll "academicpages" template has been removed.
- Done: publication list (34 entries) in `data/publications.toml`, rendered by
  `scripts/publications.py`, built from ORCID, Google Scholar and Crossref.
- Done: GitHub Actions workflow `.github/workflows/pages.yml` that deploys `site/`.
- Left: commit and push the workflow fix, check that the deploy succeeds and the live site
  works, then the open decisions and checks below.

## Goal

Andre's original request (moved here from CLAUDE.md on 2026-12-17, verbatim):

> I want to update my personal website (https://amchagas.github.io).
> Please prepare a simple static website with what you know about me. This should be aiming towards an academic
> audience, but also presenting prisma science.
>
> The website should have english and portuguese translations, with english as the base language.
>
> This website should be deployable from githubpages
>
> Here is my google scholar profiel with up to date information on my publications:
> https://scholar.google.com/citations?user=CGSly_wAAAAJ&hl=en

## Inputs

- Google Scholar profile (above): 37 works listed on 2026-12-17; the page showed a "Show more" button, so it may have more.
- ORCID 0000-0003-2609-3017: 28 records, incomplete (missing 8 papers that Scholar has).
- Crossref / doi.org metadata for every DOI.
- Old site content (`_pages/about.md`, `_pages/cv.md`, `_publications/`), in git history before this rebuild.
- prismascience.net (home, /sobre, /produtos, /contactus) for the Prisma page.
- Roles confirmed by Andre on 2026-12-17 (see the CV page). Public contact: info@prismascience.net.

## Done when

- Andre has proofread both languages, especially the Portuguese.
- GitHub Pages source is set to "GitHub Actions" and the workflow deploys without errors.
- The live site shows all pages in both languages, the language switch works on each page,
  and Plausible records visits.

## Open decisions

- Plausible: the pages load the standard `plausible.io/js/script.js` snippet with
  `data-domain="amchagas.github.io"`. Confirm the site exists in the Plausible account, or replace
  the snippet with the one the dashboard gives (newer accounts get a site-specific script), or remove it.
- ORCID lists Sussex employment as Research Bioengineer (2019–2022) and Scientific Officer (2022–2025);
  the old cv.md, which the CV page follows, has Scientific Officer in Bioengineering 2019–2025. Which is right?
- Positions between the MSc (2012) and Sussex (2019) are not on the CV; ORCID has Tübingen 2010–2015 without a role.
- Left out of the publication list: "Lab in a Suitcase" (Scholar lists "AC Maia", no year) and
  "Open Hardware Makers – A conversation with …" (no year or venue). Add them if they are yours.
- Prisma's own site: the "Open Flexure manual" product links to the motorised microscope's shop page,
  and no page has a licence statement or repository link.
