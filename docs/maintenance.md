# Maintaining the homepage

## Preview changes

Use Python 3.12, Node.js 22 and Chrome. Set `CHROME_PATH` if Chrome is installed in a custom location.

```sh
npm ci --ignore-scripts
npm run check
npm run preview
```

Open the [local preview](http://127.0.0.1:8090/). After editing the source, run `npm run check` again and refresh the page. This rebuilds the HTML, CV, citations and sitemap, then runs the browser tests.

## Update the site

- [Profile](../content/profile.json) contains the bio, contact links, education and CV. Keep both languages, the CV summary and the [page description](../src/build.py) in sync.
- [Papers](../content/papers.json) lists publications in display order. Copy a similar entry, choose a unique `id` and BibTeX `key`, and keep the `id` stable for links. Use `YYYY-MM` for `date`, an arXiv identifier for `ax`, and comma-separated names for `names`. Set `equal` to the number of joint first authors if applicable.
- Match the space-separated `topics` to the IDs in the profile. Supply the research question in `en` and `zh` and a short `cv_label`. Papers without a custom [illustration](../src/overviews.py) use a default drawing.
- Omit `venue` for a preprint. When it appears in a journal or proceedings, update the same entry with the venue, official links, DOI and citation data.
- [News](../content/news.json) can link to a paper by setting `paper` to its ID and wrapping the link text in square brackets. Edit [honors](../content/honors.json) separately.

The [Pages workflow](../.github/workflows/pages.yml) tests pull requests and publishes only the generated `dist/` folder after checks pass on `main`. Keep private files out of the repository.

Images and research materials belong to their respective owners. Font licenses are in [assets/fonts](../assets/fonts/).
