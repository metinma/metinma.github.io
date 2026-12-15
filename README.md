# metinma.github.io

Personal website at https://mehmetalimetin.com: CV. Plain HTML and CSS,
no build step, served by GitHub Pages. The `CNAME` file holds the custom domain;
keep it in place.

```
index.html             About page, laid out as a CV (home page)
cv.pdf                 one-page PDF of the About page (generated from index.html)
404.html               shown by GitHub Pages for any missing page
robots.txt             lets search engines crawl everything, points to the sitemap
sitemap.xml            list of public pages for search engines
style.css              all styling, incl. light/dark palette
assets/icon.svg        favicon
```

## PDF version of the CV

`cv.pdf` is printed from `index.html` using the page's print styles, which hide
the header, download link and footer and lay the CV out on one A4 page.
Whenever the About page changes, regenerate it from the repository root:

```bash
chromium --headless --no-pdf-header-footer --print-to-pdf=cv.pdf index.html
```

Then check it is still exactly one page (`pdfinfo cv.pdf`). If it spills onto a
second page, tighten the spacing in the `@media print` block of `style.css`;
keep body text at 9 pt or larger.

## Blog

The blog was taken off the site in December 2026. It is kept, with its posts,
feed and styles, on the `blog` branch. To bring it back, restore `blog/`, the
Blog menu link and feed link in `index.html` and `404.html`, the blog styles
in `style.css` and the blog URLs in `sitemap.xml` from that branch.

## Colors

All colors are CSS variables at the top of `style.css`: one set for light mode
and one inside `@media (prefers-color-scheme: dark)`. Change them there and
the whole site follows.
