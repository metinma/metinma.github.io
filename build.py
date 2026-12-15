#!/usr/bin/env python3
"""Build the site from cv.yml.

Writes the finished site to _site/:
  index.html, cv.pdf          English
  tr/index.html, tr/cv.pdf    Turkish
  plus style.css, assets/, 404.html and the other static files, copied as is.

GitHub runs this on every push to main (.github/workflows/build.yml) and
publishes _site/. To preview on your own computer:

  pip install pyyaml
  python build.py            # pages and PDFs (needs Chrome or Chromium)
  python build.py --no-pdf   # pages only

then open _site/index.html. Set CHROME=/path/to/chrome if it isn't found.
Each PDF must be exactly one page, or the build stops with an error.
"""

import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
STATIC = ["style.css", "assets", "404.html", "CNAME", "robots.txt", "sitemap.xml"]
SITE = "https://mehmetalimetin.com/"   # replaced by `website` from cv.yml in main()
LANGS = ["en", "tr"]

# Words that belong to the page rather than to the CV.
UI = {
    "en": {
        "locale": "en_US", "path": "", "pdf_name": "Mehmet_Ali_Metin_CV.pdf",
        "skip": "Skip to content", "profile": "Profile",
        "email": "Email", "website": "Website", "download": "Download CV (PDF)",
        "certificate": "Certificate", "view_certificate": "View certificate",
        "education": "Education", "experience": "Experience",
        "research": "Research &amp; Projects",
        "certifications": "Certifications &amp; Training",
        "skills": "Skills", "hobbies": "Hobbies",
        "language": "Language", "theme": "Switch between light and dark mode",
        "get_in_touch": "Get in touch", "portrait": "Portrait of",
    },
    "tr": {
        "locale": "tr_TR", "path": "tr/", "pdf_name": "Mehmet_Ali_Metin_Ozgecmis.pdf",
        "skip": "İçeriğe geç", "profile": "Profil",
        "email": "E-posta", "website": "Web sitesi", "download": "Özgeçmişi indir (PDF)",
        "certificate": "Sertifika", "view_certificate": "Sertifikayı görüntüle",
        "education": "Eğitim", "experience": "Deneyim",
        "research": "Araştırma ve Projeler",
        "certifications": "Sertifikalar ve Eğitimler",
        "skills": "Yetenekler", "hobbies": "Hobiler",
        "language": "Dil", "theme": "Açık ve koyu mod arasında geçiş yap",
        "get_in_touch": "İletişime geçin", "portrait": "Portre:",
    },
}

ICONS = {
    "email": '<rect x="2.75" y="4.75" width="18.5" height="14.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 5.5l9 7 9-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "linkedin": '<path fill="currentColor" d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>',
    "website": '<g fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9.25"/><path d="M2.75 12h18.5M12 2.75c2.6 2.7 3.9 5.8 3.9 9.25s-1.3 6.55-3.9 9.25c-2.6-2.7-3.9-5.8-3.9-9.25S9.4 5.45 12 2.75z"/></g>',
    "download": '<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5v11"/><path d="M7.5 10.25L12 14.75l4.5-4.5"/><path d="M4 16.5v3.75h16V16.5"/></g>',
    "certificate": '<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M14 2.75H5.75v18.5h12.5V7z"/><path d="M14 2.75V7h4.25"/><path d="M8.75 13.5l2.25 2.25 4.25-4.5" stroke-linecap="round"/></g>',
    "trail": '<path d="M2 20l7-12 4 6.5 2.5-3.5L22 20z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M7.2 11.2l1.8 1.3 1.8-1.4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>',
    "moon": '<path d="M20 14.5A8.25 8.25 0 0 1 9.5 4a8.25 8.25 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "sun": '<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.25"/><path d="M12 2.5v2.25M12 19.25v2.25M2.5 12h2.25M19.25 12h2.25M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></g>',
}


def icon(name, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


def t(value, lang):
    """Pick the language from a {en:, tr:} pair; shared text passes through.
    Text is HTML (for <strong>), so a bare & is escaped here."""
    if isinstance(value, dict):
        if lang not in value:
            sys.exit(f"cv.yml: missing '{lang}:' in {value}")
        value = value[lang]
    if value is None or isinstance(value, bool):
        sys.exit(f"cv.yml: empty or yes/no value ({value!r}); put the text in quotes if it is meant literally")
    return re.sub(r"&(?!#?\w+;)", "&amp;", str(value))


def plain(value, lang):
    """Text for attributes and metadata: no tags, quotes escaped."""
    return html.escape(html.unescape(re.sub(r"<[^>]+>", "", t(value, lang))))


def with_link(title, url, label, link_text, icon_name):
    """Title followed by a small icon link, kept on the line of the title's last word."""
    head, _, last = title.rpartition(" ")
    link = (f'<a class="icon-link icon-link-inline" href="{html.escape(url)}" title="{label}">'
            f'{icon(icon_name)}<span class="link-text">{link_text}</span></a>')
    return f'{head + " " if head else ""}<span class="nowrap">{last}&nbsp;{link}</span>'


def entry(item, lang, ui):
    title = t(item["title"], lang)
    if item.get("certificate"):
        title = with_link(title, item["certificate"], ui["view_certificate"], ui["certificate"], "certificate")
    date = t(item["date"], lang)
    if item.get("date_note"):
        date += f' ({t(item["date_note"], lang)})'
    out = [
        '            <li class="entry">',
        '              <div class="entry-head">',
        f"                <h3>{title}</h3>",
        f'                <span class="meta">{date}</span>',
        "              </div>",
        f'              <p class="org">{t(item["org"], lang)}</p>',
    ]
    if item.get("text"):
        out.append(f'              <p>{t(item["text"], lang)}</p>')
    for p in item.get("paragraphs", []):
        out.append(f"              <p>{t(p, lang)}</p>")
    if item.get("bullets"):
        out.append('              <ul class="bullets">')
        out += [f"                <li>{t(b, lang)}</li>" for b in item["bullets"]]
        out.append("              </ul>")
    out.append("            </li>")
    return "\n".join(out)


def section(key, items, lang, ui, compact=False):
    cls = "entries entries-compact" if compact else "entries"
    body = "\n".join(entry(i, lang, ui) for i in items)
    return (f'        <section class="cv-section" id="{key}">\n'
            f"          <h2>{ui[key]}</h2>\n"
            f'          <ol class="{cls}">\n{body}\n          </ol>\n'
            f"        </section>")


def term_list(key, groups, lang, ui):
    out = [f'        <section class="cv-section" id="{key}">', f"          <h2>{ui[key]}</h2>", '          <dl class="skills">']
    for g in groups:
        name = t(g["name"], lang)
        if g.get("link"):
            ln = g["link"]
            name = with_link(name, ln["url"], plain(ln["title"], lang), t(ln["text"], lang), ln.get("icon", "website"))
        out.append("            <div>")
        out.append(f"              <dt>{name}</dt>")
        out += [f"              <dd>{t(i, lang)}</dd>" for i in g["items"]]
        out.append("            </div>")
    out += ["          </dl>", "        </section>"]
    return "\n".join(out)


def page(cv, lang):
    ui = UI[lang]
    up = "../" * ui["path"].count("/")          # relative path back to the site root
    url = SITE + ui["path"]
    name = html.escape(cv["name"])
    jsonld = {
        "@context": "https://schema.org", "@type": "Person", "name": cv["name"], "url": SITE,
        "image": SITE + "assets/headshot.jpg", "email": "mailto:" + cv["email"],
        "jobTitle": html.unescape(plain(cv["job_title"], lang)),
        "affiliation": {"@type": "CollegeOrUniversity", "name": "Middle East Technical University (METU)", "url": "https://www.metu.edu.tr/"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Middle East Technical University (METU)", "url": "https://www.metu.edu.tr/"},
        "address": {"@type": "PostalAddress", "addressLocality": "Ankara", "addressCountry": "TR"},
        "knowsAbout": cv["knows_about"], "sameAs": [cv["linkedin"]],
    }
    jsonld = json.dumps(jsonld, ensure_ascii=False, indent=2).replace("\n", "\n  ")

    def contact(href, label, icon_name, text, extra=""):
        return (f'          <li{extra}><a class="icon-link" href="{href}" title="{label}">{icon(icon_name)}'
                f'<span class="link-text">{text}</span></a></li>')

    def short(u):
        return re.sub(r"^https?://(www\.)?|/$", "", u)

    lang_links = []
    for other in LANGS:
        label = other.upper()
        if other == lang:
            lang_links.append(f'<span aria-current="page">{label}</span>')
        else:
            lang_links.append(f'<a href="{up}{UI[other]["path"]}" hreflang="{other}" lang="{other}">{label}</a>')

    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{l}" href="{SITE + UI[l]["path"]}">' for l in LANGS
    ) + f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}">'

    return f"""<!DOCTYPE html>
<!-- Built by build.py from cv.yml. Edit cv.yml, not this file. -->
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name}</title>
  <meta name="description" content="{plain(cv['description'], lang)}">
  <link rel="canonical" href="{url}">
{alternates}
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{name}">
  <meta property="og:description" content="{plain(cv['share_description'], lang)}">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="{name}">
  <meta property="og:locale" content="{ui['locale']}">
  <meta property="og:image" content="{SITE}assets/headshot.jpg">
  <meta property="og:image:width" content="630">
  <meta property="og:image:height" content="756">
  <meta property="og:image:alt" content="{ui['portrait']} {name}">
  <meta name="twitter:card" content="summary">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#f3f5f8" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#171a20" media="(prefers-color-scheme: dark)">
  <script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
  <script type="application/ld+json">
  {jsonld}
  </script>
  <link rel="icon" type="image/svg+xml" href="{up}assets/icon.svg">
  <link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
  <link rel="stylesheet" href="{up}style.css">
  <script src="{up}assets/theme.js" defer></script>
</head>
<body class="page-cv">
  <a class="skip-link" href="#main">{ui['skip']}</a>

  <main id="main" class="wrap">

    <div class="site-controls no-print">
      <nav class="lang-switch" aria-label="{ui['language']}">{' <span aria-hidden="true">|</span> '.join(lang_links)}</nav>
      <button class="theme-toggle" type="button" aria-label="{ui['theme']}" title="{ui['theme']}" hidden>{icon('moon', 'icon icon-moon')}{icon('sun', 'icon icon-sun')}</button>
    </div>

    <section class="profile" aria-label="{ui['profile']}">
      <img class="avatar" src="{up}assets/headshot-small.jpg" alt="{name}" width="288" height="346">
      <div>
        <h1>{name}</h1>
        <p class="role">{t(cv['role'], lang)}</p>
        <ul class="contact">
{contact('mailto:' + cv['email'], ui['email'], 'email', cv['email'])}
{contact(cv['linkedin'], 'LinkedIn', 'linkedin', short(cv['linkedin']))}
{contact(url, ui['website'], 'website', short(url))}
{contact('cv.pdf" download="' + ui['pdf_name'], ui['download'], 'download', ui['download'], ' class="no-print"')}
        </ul>
      </div>
    </section>

    <p class="summary">{t(cv['summary'], lang)}</p>

    <div class="cv-body">
      <div class="cv-side cv-side-top">
{section('education', cv['education'], lang, ui)}
      </div>

      <div class="cv-main">

{section('experience', cv['experience'], lang, ui)}

{section('research', cv['research'], lang, ui)}

{section('certifications', cv['certifications'], lang, ui, compact=True)}
      </div>

      <div class="cv-side cv-side-bottom">
{term_list('skills', cv['skills'], lang, ui)}

{term_list('hobbies', cv['hobbies'], lang, ui)}
      </div>
    </div>

  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>© 2026 {name}</p>
      <p><a href="mailto:{cv['email']}">{ui['get_in_touch']}</a></p>
    </div>
  </footer>
</body>
</html>
"""


def find_chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for name in ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"]:
        if shutil.which(name):
            return shutil.which(name)
    for path in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]:
        if os.path.exists(path):
            return path
    sys.exit("Chrome or Chromium not found. Set CHROME=/path/to/chrome, or use --no-pdf.")


def page_count(pdf):
    """Pages in the PDF, or None if pdfinfo (poppler) isn't installed."""
    if not shutil.which("pdfinfo"):
        return None
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    match = re.search(r"Pages:\s+(\d+)", info.stdout)
    if not match:
        sys.exit(f"pdfinfo could not read {pdf}:\n{info.stderr}")
    return int(match.group(1))


def print_pdf(chrome, html_file, pdf):
    run = subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                          f"--print-to-pdf={pdf}", html_file.as_uri()],
                         capture_output=True, text=True)
    if run.returncode != 0 or not pdf.exists():
        sys.exit(f"Chrome did not print {pdf.relative_to(OUT)}:\n{run.stderr}")
    pages = page_count(pdf)
    if pages is None:
        print(f"  {pdf.relative_to(OUT)}: written; install poppler (pdfinfo) to check it is one page")
        return
    if pages != 1:
        sys.exit(f"{pdf.relative_to(OUT)} has {pages} pages; it must fit on one. "
                 "Shorten the text or tighten the @media print block in style.css.")
    print(f"  {pdf.relative_to(OUT)}: 1 page")


def main():
    global SITE
    cv = yaml.safe_load((ROOT / "cv.yml").read_text(encoding="utf-8"))
    SITE = cv["website"].rstrip("/") + "/"
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name in STATIC:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, OUT / name)
        elif src.exists():
            shutil.copy2(src, OUT / name)
    chrome = None if "--no-pdf" in sys.argv else find_chrome()
    for lang in LANGS:
        folder = OUT / UI[lang]["path"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(page(cv, lang), encoding="utf-8")
        print(f"  {UI[lang]['path']}index.html")
        if chrome:
            print_pdf(chrome, folder / "index.html", folder / "cv.pdf")


if __name__ == "__main__":
    main()
