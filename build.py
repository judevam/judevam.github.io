#!/usr/bin/env python3
"""
Builds projects.generated.js from the folders inside  projects/

Each project is a folder:   projects/my-project/
    project.md      <- your writing (see projects/_TEMPLATE/project.md)
    *.jpg, *.png, *.mp4 ...   <- drop photos/videos right next to it

Also writes a real HTML page for every project (projects/<name>/index.html) so link
previews and search engines see the content, plus sitemap.xml and robots.txt.

Run:  python build.py        (or double-click update.bat to build + publish)
"""
import html as _html, json, re, sys
from pathlib import Path
from string import Template

ROOT = Path(__file__).parent
PROJECTS = ROOT / "projects"
OUT = ROOT / "projects.generated.js"

SITE_URL = "https://judevam.github.io"   # no trailing slash; used for link previews + sitemap
SITE_NAME = "Jude Vamenta"

IMG = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".avif"}
VID = {".mp4", ".mov", ".webm", ".m4v"}
EMBED = re.compile(r"^https?://(www\.)?(youtube\.com|youtu\.be|vimeo\.com)/\S+$")


def parse_front(text):
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.strip().startswith("#"):
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        body = m.group(2)
    return meta, body


def media_kind(ref):
    ext = Path(ref.split("?")[0]).suffix.lower()
    if EMBED.match(ref) or ext in VID:
        return "video"
    return "image"


def resolve(ref, folder_url):
    return ref if re.match(r"^https?://", ref) else f"{folder_url}/{ref}"


def parse_body(body, folder, folder_url, used, warnings):
    blocks, text_buf = [], []

    def flush_text():
        if text_buf:
            txt = "\n".join(text_buf).strip()
            if txt:
                blocks.append({"type": "text", "text": txt})
            text_buf.clear()

    def add_media(kind, src, caption=""):
        if not re.match(r"^https?://", src):
            if not (folder / src).exists():
                warnings.append(f"  ! {folder.name}: file not found: {src}")
            used.add(src)
        url = resolve(src, folder_url)
        if kind == "image":
            # consecutive images become one gallery
            if blocks and blocks[-1]["type"] == "gallery" and not any(text_buf):
                text_buf.clear()          # blank lines between photos don't break the gallery
                blocks[-1]["images"].append({"src": url, "caption": caption})
            else:
                flush_text()
                blocks.append({"type": "gallery", "images": [{"src": url, "caption": caption}]})
        else:
            flush_text()
            blocks.append({"type": "video", "src": url})

    in_code, code_buf = False, []
    for raw in body.splitlines():
        if raw.strip().startswith("```"):          # ``` fenced code block: kept exactly as written
            if in_code:
                blocks.append({"type": "code", "text": "\n".join(code_buf).strip("\n")})
                code_buf, in_code = [], False
            else:
                flush_text()
                in_code = True
            continue
        if in_code:
            code_buf.append(raw.rstrip())
            continue
        line = raw.strip()
        if not line:
            text_buf.append("")
            continue
        h = re.match(r"^#{1,3}\s+(.*)$", line)
        if h:
            flush_text()
            blocks.append({"type": "heading", "text": h.group(1)})
            continue
        # one or more ![caption](file) on a line
        imgs = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", line)
        if imgs and re.sub(r"!\[[^\]]*\]\([^)]+\)", "", line).strip() == "":
            for cap, src in imgs:
                add_media(media_kind(src), src.strip(), cap.strip())
            continue
        v = re.match(r"^@video\((.+)\)$", line)
        if v:
            add_media("video", v.group(1).strip())
            continue
        if EMBED.match(line):
            add_media("video", line)
            continue
        text_buf.append(line)
    if in_code and code_buf:
        blocks.append({"type": "code", "text": "\n".join(code_buf).strip("\n")})
    flush_text()
    return blocks


def build_project(folder):
    md = folder / "project.md"
    if not md.exists():
        return None, []
    warnings = []
    meta, body = parse_front(md.read_text(encoding="utf-8-sig"))
    folder_url = f"projects/{folder.name}"
    used = set()
    blocks = parse_body(body, folder, folder_url, used, warnings)

    # Anything dropped in the folder but not referenced in the text -> "More photos/videos" at the end
    extras_i, extras_v = [], []
    for f in sorted(folder.iterdir()):
        if f.name in used or f.name == "project.md":
            continue
        ext = f.suffix.lower()
        if ext in IMG:
            extras_i.append({"src": f"{folder_url}/{f.name}", "caption": ""})
        elif ext in VID:
            extras_v.append(f"{folder_url}/{f.name}")
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() in IMG and f.stat().st_size > 1_500_000:
            warnings.append(f"  ! {folder.name}: {f.name} is {f.stat().st_size/1e6:.1f} MB - run optimize.py")
        elif f.suffix.lower() in VID and f.stat().st_size > 25_000_000:
            warnings.append(f"  ! {folder.name}: {f.name} is {f.stat().st_size/1e6:.0f} MB - consider a YouTube link instead")
    if extras_i or extras_v:
        blocks.append({"type": "heading", "text": "More"})
        if extras_i:
            blocks.append({"type": "gallery", "images": extras_i})
        for v in extras_v:
            blocks.append({"type": "video", "src": v})

    thumb = meta.get("thumbnail", "")
    if thumb:
        thumb = resolve(thumb, folder_url)
    else:
        first = next((i for b in blocks if b["type"] == "gallery" for i in b["images"]), None)
        thumb = first["src"] if first else ""

    title = meta.get("title") or folder.name.replace("-", " ").title()
    project = {
        "id": folder.name,
        "code": meta.get("code", ""),
        "title": title,
        "year": meta.get("year", ""),
        "summary": meta.get("summary", ""),
        "stack": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        "thumbnail": thumb,
        # optional: which part of the cover photo the homepage card keeps, e.g.  thumbpos: center top
        "thumbPos": meta.get("thumbpos", ""),
        "externalLink": meta.get("link", ""),
        # old URLs that should keep working, e.g.  aliases: project-one, project-two
        "aliases": [t.strip() for t in meta.get("aliases", "").split(",") if t.strip()],
        "details": {},
        # "At a glance" box: front matter  glance: Label: text | Label: text | ...
        "glance": [tuple(x.strip() for x in part.split(":", 1)) for part in meta.get("glance", "").split(" | ") if ":" in part],
        "blocks": blocks,
        "_order": meta.get("order", ""),
    }
    return project, warnings


# ---------------------------------------------------------------------------
# Static project pages
# ---------------------------------------------------------------------------
def esc(t):
    return _html.escape(str(t), quote=True)


def inline_md(text):
    """**bold**, *italic*, `code`, [text](https://...) - mirrors what Notion exports contain."""
    t = _html.escape(text, quote=False)
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s"]+|mailto:[^)\s"]+)\)',
               r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', t)
    t = re.sub(r"\[([^\]]+)\]\(([\w\-.]+\.[A-Za-z0-9]{1,5})\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(^|[^*])\*([^*\s][^*]*)\*(?!\*)", r"\1<em>\2</em>", t)
    return t


def rich_text(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    out, lst = [], None

    def close():
        nonlocal lst
        if lst:
            out.append(f"</{lst}>")
            lst = None

    for line in lines:
        ul = re.match(r"^[-*]\s+(.*)$", line)
        ol = re.match(r"^\d+[.)]\s+(.*)$", line)
        if ul or ol:
            tag = "ul" if ul else "ol"
            if lst != tag:
                close()
                out.append(f"<{tag}>")
                lst = tag
            out.append(f"<li>{inline_md((ul or ol).group(1))}</li>")
        else:
            close()
            out.append(f"<p>{inline_md(line)}</p>")
    close()
    return "\n".join(out)


def video_embed(src, title):
    yt = re.search(r"(?:youtube\.com/watch\?v=|youtube\.com/shorts/|youtube\.com/embed/|youtu\.be/)([\w-]+)", src)
    vm = re.search(r"vimeo\.com/(\d+)", src)
    if yt:
        return (f'<iframe src="https://www.youtube.com/embed/{yt.group(1)}" title="{esc(title)}" loading="lazy" '
                'frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; '
                'picture-in-picture" allowfullscreen></iframe>')
    if vm:
        return (f'<iframe src="https://player.vimeo.com/video/{vm.group(1)}" title="{esc(title)}" loading="lazy" '
                'frameborder="0" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>')
    return f'<video controls preload="metadata" src="{esc(src)}" aria-label="{esc(title)}"></video>'


def image_size(folder, rel):
    try:
        from PIL import Image
        with Image.open(folder / rel) as im:
            return im.size
    except Exception:
        return None


def page_src(src, slug):
    """projects/<slug>/file.jpg -> file.jpg  (the page lives in that same folder)."""
    prefix = f"projects/{slug}/"
    return src[len(prefix):] if src.startswith(prefix) else src


def render_blocks_html(p, folder):
    slug, title = p["id"], p["title"]
    sections, cur = [], []
    n_img, n_vid = 0, 0

    def flush():
        nonlocal cur
        if cur:
            sections.append(cur)
        cur = []

    if p.get("glance"):
        rows = "".join(f'<div><dt>{esc(k)}</dt><dd>{inline_md(v)}</dd></div>' for k, v in p["glance"])
        sections.append([f'<h2 class="section-title">At a glance</h2><dl class="glance">{rows}</dl>'])
    for b in p["blocks"]:
        if b["type"] == "heading":
            flush()
            cur.append(f'<h2 class="section-title">{esc(b["text"])}</h2>')
        elif b["type"] == "text":
            cur.append(f'<div class="about-text">{rich_text(b["text"])}</div>')
        elif b["type"] == "gallery":
            figs = []
            for i in b["images"]:
                n_img += 1
                src = page_src(i["src"], slug)
                cap = i["caption"]
                alt = cap or f"{title} - photo {n_img}"
                size = image_size(folder, src) if not src.startswith("http") else None
                dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
                figs.append(
                    f'<figure style="margin:0"><a class="zoom" href="{esc(src)}" data-caption="{esc(cap)}">'
                    f'<img src="{esc(src)}" alt="{esc(alt)}"{dims} loading="lazy" decoding="async"></a>'
                    + (f'<figcaption class="meta-line">{esc(cap)}</figcaption>' if cap else "")
                    + "</figure>")
            cls = "image-gallery single" if len(figs) == 1 else "image-gallery"   # a lone image (diagram, screenshot) gets shown larger
            cur.append(f'<div class="{cls}">' + "".join(figs) + "</div>")
        elif b["type"] == "code":
            n_lines = b["text"].count("\n") + 1
            pre = f'<pre><code>{esc(b["text"])}</code></pre>'
            cur.append(pre if n_lines <= 30 else
                       f'<details class="code-block"><summary>Show code ({n_lines} lines)</summary>{pre}</details>')
        elif b["type"] == "video":
            n_vid += 1
            cur.append(f'<div class="video-wrapper">{video_embed(page_src(b["src"], slug), f"{title} - video {n_vid}")}</div>')
    flush()
    return "\n".join(f'<section><div class="wrap">{"".join(s)}</div></section>' for s in sections)


PAGE = Template("""<!DOCTYPE html>
<!-- AUTO-GENERATED by build.py from project.md. Edit project.md, not this file. -->
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>$title - $site</title>
  <meta name="description" content="$desc" />
  <link rel="canonical" href="$url" />
  <link rel="icon" type="image/svg+xml" href="../../favicon.svg" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="$site" />
  <meta property="og:title" content="$title" />
  <meta property="og:description" content="$desc" />
  <meta property="og:url" content="$url" />
  $ogimage
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../style.css" />
</head>
<body>

  <header class="hero project-hero">
    <div class="wrap hero-inner">
      <a class="back-link" href="../../index.html#projects">&larr; Back to all projects</a>
      $eyebrow
      <h1 class="name" style="font-size: clamp(2rem, 5vw, 3rem);">$title</h1>
      <p class="role">$year</p>
      <div class="stack-tags" style="margin-top: 16px;">$tags</div>
$toplink    </div>
  </header>

  <main>
    <div id="project-blocks">
$blocks
    </div>
$external
  </main>

  <footer>
    <div class="wrap">
      <a class="back-link" href="../../index.html#projects">&larr; Back to all projects</a>
    </div>
  </footer>

  <script src="../../lightbox.js" defer></script>
</body>
</html>
""")


def write_page(p, folder):
    thumb = p["thumbnail"]
    ogimage = ""
    if thumb:
        url = thumb if thumb.startswith("http") else f"{SITE_URL}/{thumb}"
        ogimage = f'<meta property="og:image" content="{esc(url)}" />'
    external, toplink = "", ""
    link = p["externalLink"]
    if link and "github.com" in link:
        # GitHub projects get a button right at the top of the page
        toplink = ('      <div class="hero-actions" style="margin-top: 24px;">'
                   f'<a class="resume-btn" href="{esc(link)}" target="_blank" rel="noopener noreferrer">View on GitHub &#8599;</a>'
                   '</div>\n')
    elif link:
        external = ('    <section><div class="wrap"><h2 class="section-title">Link</h2><div class="contact-links">'
                    f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">View live link &#8599;</a>'
                    '</div></div></section>')
    page = PAGE.substitute(
        title=esc(p["title"]), site=esc(SITE_NAME), desc=esc(p["summary"] or f'{p["title"]} - project by {SITE_NAME}'),
        url=f'{SITE_URL}/projects/{p["id"]}/', ogimage=ogimage, eyebrow=(f'<p class="eyebrow">{esc(p["code"])}</p>' if p["code"] else ""), year=esc(p["year"]),
        tags="".join(f'<span class="tag">{esc(t)}</span>' for t in p["stack"]),
        blocks=render_blocks_html(p, folder), external=external, toplink=toplink)
    (folder / "index.html").write_text(page, encoding="utf-8")


def write_home_cards(projects):
    """Write the project cards straight into index.html so they exist without JavaScript."""
    idx = ROOT / "index.html"
    html = idx.read_text(encoding="utf-8")
    cards = []
    for p in projects:
        thumb = (f'<img class="project-thumb" src="{esc(p["thumbnail"])}" alt="{esc(p["title"])}" loading="lazy"'
                 + (f' style="object-position:{esc(p["thumbPos"])}"' if p["thumbPos"] else "") + " />"
                 if p["thumbnail"] else "")
        code = f'<span class="project-code">{esc(p["code"])}</span>' if p["code"] else ""
        tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in p["stack"])
        cards.append(
            f'<a class="project-card fade-in" href="projects/{esc(p["id"])}/" style="text-decoration:none;color:inherit">'
            f'{thumb}<div class="project-body"><div class="project-title-row">{code}'
            f'<span class="project-year">{esc(p["year"])}</span></div>'
            f'<h3 class="project-title">{esc(p["title"])}</h3><p class="project-summary">{esc(p["summary"])}</p>'
            f'<div class="stack-tags">{tags}</div><span class="read-more">View details &rarr;</span></div></a>')
    new = re.sub(r"(<!-- PROJECTS:START[^>]*-->).*?(<!-- PROJECTS:END -->)",
                 lambda m: m.group(1) + "\n" + "\n".join(cards) + "\n" + m.group(2), html, flags=re.S)
    if new != html:
        idx.write_text(new, encoding="utf-8")


def write_sitemap(projects):
    urls = [f"{SITE_URL}/", f"{SITE_URL}/resume.html"] + [f"{SITE_URL}/projects/{p['id']}/" for p in projects]
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")


def main():
    PROJECTS.mkdir(exist_ok=True)
    built, all_warn = [], []
    for folder in sorted(PROJECTS.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        p, w = build_project(folder)
        if p:
            built.append(p)
            all_warn += w
            print(f"  + {p['title']}  ({len(p['blocks'])} blocks)")

    def key(p):
        try:
            return (0, float(p["_order"]))
        except ValueError:
            return (1, p["id"])

    built.sort(key=key)
    for p in built:
        p.pop("_order")
        write_page(p, PROJECTS / p["id"])
    write_sitemap(built)
    write_home_cards(built)
    # the homepage only needs card info; the full text lives in each project's own page
    built = [{k: v for k, v in p.items() if k not in ("blocks", "details", "glance")} for p in built]

    js = ("// AUTO-GENERATED by build.py from the projects/ folder. Don't edit by hand.\n"
          "(CONTENT.projects = CONTENT.projects || []).push(...%s);\n"
          % json.dumps(built, indent=1, ensure_ascii=False))
    OUT.write_text(js, encoding="utf-8")
    print(f"Wrote {OUT.name} with {len(built)} project(s).")
    for w in all_warn:
        print(w)


if __name__ == "__main__":
    main()
