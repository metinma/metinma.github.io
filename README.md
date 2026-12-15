# metinma.github.io

Personal website at https://mehmetalimetin.com: CV in English and Turkish.
Plain HTML and CSS, published by GitHub Pages. The `CNAME` file holds the
custom domain; keep it in place.

```
cv.yml                 THE CV: all its text, in English and Turkish. Edit this.
build.py               builds the site from cv.yml into _site/
.github/workflows/     runs build.py on GitHub and publishes _site/
style.css              all styling, incl. light/dark palette and print layout
assets/theme.js        light/dark toggle
assets/                photos; icon.svg (favicon) and apple-touch-icon.png
                       (phone home screen): "MM" in Inter Bold, drawn as shapes;
                       the tab icon has no background
404.html               shown by GitHub Pages for any missing page
robots.txt             lets search engines crawl everything, points to the sitemap
sitemap.xml            list of public pages for search engines
```

## Editing the CV

Edit `cv.yml` (on github.com is fine) and commit to `main`. GitHub then builds
and publishes, in a minute or two:

```
/              English page      /tr/           Turkish page
/cv.pdf        English PDF       /tr/cv.pdf     Turkish PDF
```

There is no `index.html` or `cv.pdf` in the repository any more: they are
built. Each text in `cv.yml` that differs by language has an `en:` and a `tr:`
line; text that is the same in both is written once. Words that belong to the
page rather than the CV (section headings, button labels) are in `UI` at the
top of `build.py`.

Each PDF must stay exactly one A4 page. If one spills onto a second page, the
build fails, the site stays as it was, and GitHub emails you. Shorten the text
or tighten the `@media print` block of `style.css` (keep body text at 9 pt or
larger). The Actions tab shows each build; a pull request's build has the
finished site, PDFs included, under Artifacts.

To preview on your own computer (needs Python and Chrome):

```bash
pip install pyyaml
python build.py            # or: python build.py --no-pdf
```

then open `_site/index.html` (on your computer the EN link on the Turkish page
opens the folder rather than the page; online it works). The PDFs printed on GitHub use the Inter font;
your computer's may differ slightly.

## Language and light/dark mode

English is the default at the main address; there is no automatic redirect by
browser language. Each page tells search engines about the other (hreflang), so
Turkish searchers are shown the Turkish page. The `EN | TR` switch is a plain
link.

The site follows the visitor's system light/dark setting. The sun/moon button
overrides it and remembers the choice in that browser; choosing the system's
own mode again goes back to following the system. The PDFs are always light.

## Blog

The blog was taken off the site in December 2026. It is kept, with its posts,
feed and styles, on the `blog` branch. To bring it back, restore `blog/`, the
Blog menu link and feed link in `build.py` and `404.html`, the blog styles
in `style.css` and the blog URLs in `sitemap.xml` from that branch.

## Colors

All colors are CSS variables at the top of `style.css`: one set for light mode
and the dark set, which appears twice (once for the system setting, once for
the toggle) and must be changed in both places. The whole site follows.
