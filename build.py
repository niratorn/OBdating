"""Build the two copies of the page from src/.

index.html          full HTML document for GitHub Pages and for opening from disk.
                    SheetJS and the fonts are served from this repo, so the page never
                    contacts another site, and a Content-Security-Policy locks that in.
dist/artifact.html  page content for the claude.ai artifact (SheetJS from cdnjs,
                    Google Fonts; the claude.ai viewer applies its own policy).

Edit files in src/ only, then run:  python build.py
"""
import base64
import hashlib
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
XLSX_LOCAL = ROOT / "vendor" / "xlsx-0.18.5.full.min.js"
XLSX_CDN = "https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"
FONTS_CSS = ROOT / "fonts" / "fonts.css"

TITLE = "วงล้ออายุครรภ์"
# Search engines. The public page is open to indexing so students can find it by searching
# "OB dating". The artifact copy keeps noindex. SITE_URL must match the address Pages serves.
SITE_URL = "https://niratorn.github.io/OBdating/"
PAGE_TITLE = "คำนวณอายุครรภ์ | วงล้ออายุครรภ์ GA และ EDC | PCH OB Dating"
DESCRIPTION = (
    "คำนวณอายุครรภ์ (GA) และวันกำหนดคลอด (EDC) ด้วยวงล้ออายุครรภ์ออนไลน์ PCH OB Dating "
    "จาก LMP และอัลตราซาวด์ พร้อมเกณฑ์ redating และบรรทัดรายงาน GA สำหรับนักศึกษาแพทย์และแพทย์ "
    "OB dating calculator for gestational age and due date."
)
SEO = "\n".join([
    '<meta name="robots" content="index, follow">',
    f'<meta name="description" content="{DESCRIPTION}">',
    f'<link rel="canonical" href="{SITE_URL}">',
    '<meta property="og:type" content="website">',
    '<meta property="og:site_name" content="PCH OB Dating">',
    f'<meta property="og:title" content="{PAGE_TITLE}">',
    f'<meta property="og:description" content="{DESCRIPTION}">',
    f'<meta property="og:url" content="{SITE_URL}">',
    f'<meta property="og:image" content="{SITE_URL}icons/icon-512.png">',
    '<meta property="og:image:alt" content="วงล้ออายุครรภ์ PCH OB Dating">',
    '<meta property="og:locale" content="th_TH">',
])
# Name under the icon when the page is added to a phone's home screen. The icon files are
# made by icons/make_icons.py. Neither the title of the page nor the artifact copy changes.
APP_NAME = "PCH OB Dating"
HOME_SCREEN = "\n".join([
    f'<meta name="apple-mobile-web-app-title" content="{APP_NAME}">',
    f'<meta name="application-name" content="{APP_NAME}">',
    '<link rel="apple-touch-icon" sizes="180x180" href="icons/apple-touch-icon.png">',
    '<link rel="icon" type="image/png" sizes="32x32" href="icons/icon-32.png">',
    '<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">',
    '<link rel="manifest" href="manifest.webmanifest">',
])
GOOGLE_FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=IBM+Plex+Sans+Thai:wght@400;500;600&family=Trirong:wght@500;600&display=swap">'
)


def read(name):
    return (SRC / name).read_text(encoding="utf-8")


def safe_inline(js):
    # A literal "</script" inside an inline script would end it early.
    return js.replace("</script", "<\\/script")


def sha256(text):
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode() + "'"


def main():
    css = read("styles.css")
    body = read("body.html")
    core = read("core.js")
    app = read("app.js")
    DIST.mkdir(exist_ok=True)

    meta = '<meta name="robots" content="noindex, nofollow">'

    artifact = "\n".join([
        f"<title>{TITLE}</title>",
        meta,
        GOOGLE_FONTS,
        f"<style>\n{css}</style>",
        body,
        f'<script defer src="{XLSX_CDN}"></script>',
        f"<script>\n{safe_inline(core)}</script>",
        f"<script>\n{safe_inline(app)}</script>",
        "",
    ])
    (DIST / "artifact.html").write_text(artifact, encoding="utf-8")

    # Standalone page: exact text of every inline block, so the policy can list their hashes.
    style_text = "\n" + FONTS_CSS.read_text(encoding="utf-8") + css
    scripts = [
        "\n" + safe_inline(core),
        "\n" + safe_inline(app),
        "\n" + safe_inline(XLSX_LOCAL.read_text(encoding="utf-8")) + "\n",
    ]
    csp = "; ".join([
        "default-src 'none'",
        "script-src " + " ".join(sha256(s) for s in scripts),
        "style-src " + sha256(style_text),
        "font-src 'self'",
        "img-src 'self' data:",
        "manifest-src 'self'",
        "connect-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "object-src 'none'",
    ])
    index = "\n".join([
        "<!doctype html>",
        '<html lang="th">',
        "<head>",
        '<meta charset="utf-8">',
        f'<meta http-equiv="Content-Security-Policy" content="{csp}">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<meta name="referrer" content="no-referrer">',
        SEO,
        f"<title>{PAGE_TITLE}</title>",
        HOME_SCREEN,
        f"<style>{style_text}</style>",
        "</head>",
        "<body>",
        body,
        f"<script>{scripts[0]}</script>",
        f"<script>{scripts[1]}</script>",
        "<!-- SheetJS Community Edition 0.18.5, Apache License 2.0, https://sheetjs.com -->",
        f"<script>{scripts[2]}</script>",
        "</body>",
        "</html>",
        "",
    ])
    (ROOT / "index.html").write_text(index, encoding="utf-8")

    for p in (DIST / "artifact.html", ROOT / "index.html"):
        print(f"{p.name}: {p.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
