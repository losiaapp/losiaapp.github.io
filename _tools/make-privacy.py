"""Build the privacy pages for the extra app languages.

The policy text lives in the app repo (D:/losia/docs/privacy-policy.<lang>.md);
this script turns each translation into <lang>/privacy/index.html using the
same layout as en/privacy/. TR (/gizlilik/) and EN (/en/privacy/) are kept by
hand. Run again whenever a translation changes:

    python _tools/make-privacy.py [path-to-losia-docs]
"""

import html
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DOCS = Path(ARGS[0]) if ARGS else Path("D:/losia/docs")
VERSION = "20261225b"  # keep in step with the ?v= tag on the other pages

# code, html lang, native name, page path from the site root
LANGS = [
    ("tr", "tr", "Türkçe", "gizlilik/"),
    ("en", "en", "English", "en/privacy/"),
    ("es", "es", "Español", "es/privacy/"),
    ("fr", "fr", "Français", "fr/privacy/"),
    ("de", "de", "Deutsch", "de/privacy/"),
    ("pt", "pt-BR", "Português", "pt/privacy/"),
    ("ja", "ja", "日本語", "ja/privacy/"),
    ("id", "id", "Bahasa Indonesia", "id/privacy/"),
    ("ru", "ru", "Русский", "ru/privacy/"),
]

# Big two-line heading, as on the EN page ("Privacy / policy."): the policy
# title from the translation, only split across two lines.
HEADINGS = {
    "es": "Política de<br><em>privacidad.</em>",
    "fr": "Politique de<br><em>confidentialité.</em>",
    "de": "Datenschutz-<br><em>erklärung.</em>",
    "pt": "Política de<br><em>privacidade.</em>",
    "ja": "プライバシー<br><em>ポリシー</em>",
    "id": "Kebijakan<br><em>Privasi.</em>",
    "ru": "Политика<br><em>конфиденци&shy;альности.</em>",
}

# Section anchors, in the order of the policy (same as en/privacy/).
IDS = ["storage", "collection", "permissions", "speech-and-ratings", "backup",
       "deleting", "children", "changes", "contact"]


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)


def plain(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)


def blocks(lines):
    """Split lines into paragraphs and bullet lists."""
    out, para, items = [], [], []
    for line in lines + [""]:
        if line.startswith("- "):
            items.append(line[2:])
        elif line.strip():
            para.append(line.strip())
        else:
            if para:
                out.append(("p", " ".join(para)))
                para = []
            if items:
                out.append(("ul", items))
                items = []
    return out


def parse(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    lines = text.strip().splitlines()
    title = lines[0].removeprefix("# ").split(" – ", 1)[1]
    date = lines[2].strip("*")
    body = "\n".join(lines[3:])
    parts = re.split(r"^## ", body, flags=re.M)
    lede = " ".join(parts[0].split())
    sections = []
    for part in parts[1:]:
        head, *rest = part.splitlines()
        sections.append((head.strip(), blocks(rest)))
    assert len(sections) == len(IDS), f"{path.name}: {len(sections)} sections"
    return title, date, lede, sections


def menu(current, prefix):
    rows = []
    for code, lang, name, page in LANGS:
        cur = ' aria-current="page"' if code == current else ""
        rows.append(f'            <li><a href="{prefix}{page}" hreflang="{lang}" lang="{lang}"{cur}>'
                    f'{name} <small>{code.upper()}</small></a></li>')
    return (f'        <details class="lang-menu"><summary>{current.upper()} '
            f'<svg aria-hidden="true"><use href="#caret"/></svg></summary>\n'
            f'          <ul>\n' + "\n".join(rows) + "\n          </ul>\n        </details>")


def alternates():
    rows = [f'  <link rel="alternate" hreflang="{lang}" href="https://losia.app/{page}">'
            for _, lang, _, page in LANGS]
    rows.append('  <link rel="alternate" hreflang="x-default" href="https://losia.app/en/privacy/">')
    return "\n".join(rows)


def page(code, lang, path):
    title, date, lede, sections = parse(path)
    toc = "\n".join(f'            <li><a href="#{i}">{html.escape(h)}</a></li>'
                    for i, (h, _) in zip(IDS, sections))
    secs = []
    for n, (i, (head, body)) in enumerate(zip(IDS, sections), 1):
        out = [f'          <section id="{i}">',
               f'            <h2><span class="num">{n:02d}</span>{html.escape(head)}</h2>']
        for kind, value in body:
            if kind == "p":
                out.append(f"            <p>{inline(value)}</p>")
            else:
                out.append("            <ul>")
                out += [f"              <li>{inline(v)}</li>" for v in value]
                out.append("            </ul>")
        out.append("          </section>")
        secs.append("\n".join(out))
    sections_html = "\n\n".join(secs)
    return f"""<!doctype html>
<html lang="{lang}" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} — Losia</title>
  <meta name="description" content="{html.escape(plain(lede))}">
  <meta name="theme-color" content="#f5efe8">
  <link rel="canonical" href="https://losia.app/{code}/privacy/">
  <link rel="icon" href="../../assets/favicon.png?v=20261116">
  <link rel="apple-touch-icon" href="../../assets/apple-touch-icon.png?v=20261116">
{alternates()}
  <link rel="stylesheet" href="../../assets/style.css?v={VERSION}">
</head>
<body>
  <!-- Generated by _tools/make-privacy.py from D:/losia/docs/privacy-policy.{code}.md; edit the source, not this file. -->
  <svg width="0" height="0" style="position:absolute" aria-hidden="true">
    <symbol id="spark" viewBox="0 0 100 100">
      <path d="M50 0C54 28 72 46 100 50 72 54 54 72 50 100 46 72 28 54 0 50 28 46 46 28 50 0Z"/>
    </symbol>
    <symbol id="caret" viewBox="0 0 10 10"><path d="M1 3.5 5 7.5 9 3.5"/></symbol>
  </svg>

  <header class="masthead">
    <div class="wrap">
      <a class="wordmark" href="../../en/" hreflang="en">Losia <svg><use href="#spark"/></svg></a>
      <span class="issue"></span>
      <nav>
{menu(code, "../../")}
      </nav>
    </div>
  </header>

  <main>
    <div class="wrap">
      <section class="doc-hero">
        <span class="eyebrow">{html.escape(date)}</span>
        <h1>{HEADINGS[code]}</h1>
        <p class="lede">{inline(lede)}</p>
      </section>

      <div class="doc">
        <nav class="doc-toc" aria-label="{html.escape(title)}">
          <ol>
{toc}
          </ol>
        </nav>

        <article class="doc-body">
{sections_html}
        </article>
      </div>
    </div>
  </main>

  <footer class="footer" style="padding-top:0">
    <div class="wrap">
      <div class="footer-meta" style="border-top:1px solid var(--ink)">
        <span>© 2026 Losia</span>
        <a href="../../en/" hreflang="en">losia.app</a>
      </div>
    </div>
  </footer>

  <script src="../../assets/site.js?v={VERSION}" defer></script>
</body>
</html>
"""


if __name__ == "__main__":
    for code, lang, _, _ in LANGS[2:]:
        out = SITE / code / "privacy" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(code, lang, DOCS / f"privacy-policy.{code}.md"), encoding="utf-8", newline="\n")
        print("wrote", out.relative_to(SITE))
    # Header menu and alternates for the hand-kept TR and EN pages, to paste in.
    if "--print-tr-en" in sys.argv:
        print(menu("tr", "../"), menu("en", "../../"), alternates(), sep="\n\n")
