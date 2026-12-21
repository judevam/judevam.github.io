#!/usr/bin/env python3
"""
Turns a Notion export into projects/<slug>/project.md folders.

How to export from Notion:
  page (or database) -> "..." menu -> Export -> Format: Markdown & CSV,
  turn ON "Include subpages" and "Create folders for subpages" -> Export.

Then:
  python import_notion.py "C:/path/to/Export-xxxx.zip"          (or an unzipped folder)
  python import_notion.py export.zip --list                     show the pages found, import nothing
  python import_notion.py export.zip --only "chordian"          only pages whose title contains this
  python import_notion.py export.zip --dry-run                  show what would happen
  python import_notion.py export.zip --subpages                 also import nested subpages as projects

After importing, open each projects/<slug>/project.md and fix the front matter
(summary, tags, year) - the script fills in guesses. Then run update.bat.

What it handles: images/videos/PDFs next to the page, URL-encoded filenames, Notion's
"Property: value" header lines, YouTube/Vimeo links, callouts and toggles (turned into
plain text), and numbered/bulleted lists. Tables are not supported by the site - the
script warns when it sees one.
"""
import argparse, re, shutil, sys, tempfile, zipfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).parent
PROJECTS = ROOT / "projects"
IMG = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".avif"}
VID = {".mp4", ".mov", ".webm", ".m4v"}
EMBED = re.compile(r"^https?://(www\.)?(youtube\.com|youtu\.be|vimeo\.com)/\S+$")
HASH = re.compile(r"\s+[0-9a-f]{32}$")          # Notion appends a 32-char id to names


def clean_name(stem):
    return HASH.sub("", stem).strip()


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "project"


def safe_extract(zpath, dest):
    dest = dest.resolve()
    with zipfile.ZipFile(zpath) as z:
        for m in z.infolist():
            target = (dest / m.filename).resolve()
            if dest != target and dest not in target.parents:
                raise SystemExit(f"Refusing unsafe path in zip: {m.filename}")
        z.extractall(dest)
    # Notion sometimes nests "...-Part-1.zip" inside the export
    for inner in list(dest.rglob("*.zip")):
        sub = inner.with_suffix("")
        sub.mkdir(exist_ok=True)
        safe_extract(inner, sub)
        inner.unlink()


def find_pages(base, include_subpages):
    pages = []
    for md in sorted(base.rglob("*.md")):
        # a subpage lives in a folder named after a parent page (same name, same directory level)
        parent_md = md.parent.with_suffix(".md")
        is_sub = parent_md.exists() and parent_md != md
        # database rows: the folder has a sibling .csv/_all.csv, rows are their own projects
        if is_sub and not include_subpages:
            continue
        pages.append(md)
    return pages


def parse_page(text):
    """Returns (title, properties, body)."""
    lines = text.lstrip("\ufeff").splitlines()
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        lines = lines[1:]
    props, i = {}, 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    j = i
    while j < len(lines) and re.match(r"^[A-Za-z][\w \-/]{0,30}:\s*\S", lines[j]):
        k, v = lines[j].split(":", 1)
        props[k.strip().lower()] = v.strip()
        j += 1
    if props:
        i = j
    return title, props, "\n".join(lines[i:]).strip("\n")


class Importer:
    def __init__(self, md, dest, dry):
        self.md, self.dest, self.dry = md, dest, dry
        self.src_dirs = [md.parent, md.parent / clean_dirname(md)]
        self.copied, self.warn = {}, []

    def find(self, rel):
        rel = unquote(rel)
        for d in self.src_dirs:
            p = d / rel
            if p.exists():
                return p
        return None

    def copy(self, rel):
        if rel in self.copied:
            return self.copied[rel]
        src = self.find(rel)
        if not src:
            self.warn.append(f"file not found: {unquote(rel)}")
            return None
        name = re.sub(r"[^\w.\-]+", "-", src.name).strip("-")
        name = re.sub(r"^(Untitled|image)(-\d+)?", lambda m: "image" + (m.group(2) or ""), name)
        as_jpeg = self.is_heavy_photo(src)
        if as_jpeg:
            name = Path(name).stem + ".jpg"
        final, n = name, 2
        while final in self.copied.values():
            final = f"{Path(name).stem}-{n}{Path(name).suffix}"; n += 1
        if not self.dry:
            self.dest.mkdir(parents=True, exist_ok=True)
            if as_jpeg:
                from PIL import Image, ImageOps
                with Image.open(src) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((1600, 1600))
                    im.save(self.dest / final, "JPEG", quality=84, optimize=True, progressive=True)
            else:
                shutil.copy2(src, self.dest / final)
        self.copied[rel] = final
        return final

    @staticmethod
    def is_heavy_photo(path):
        """A big PNG that is ~0.3+ bytes per pixel is a photo saved as PNG: JPEG is ~5x smaller.
        Flat diagrams/screenshots compress to ~0.1 bytes per pixel, so they stay PNG and stay sharp."""
        if path.suffix.lower() != ".png" or path.stat().st_size < 400 * 1024:
            return False
        try:
            from PIL import Image
            with Image.open(path) as im:
                if im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 255:
                    return False                      # really transparent: keep PNG
                if "transparency" in im.info:
                    return False
                return path.stat().st_size / (im.width * im.height) > 0.3
        except Exception:
            return False

    def convert(self, body):
        out, in_code = [], False
        body = re.sub(r"</?(aside|details|summary|callout|columns|column)[^>]*>", "", body)
        for raw in body.splitlines():
            if raw.strip().startswith("```"):          # code block: copy through untouched
                in_code = not in_code
                out.append(raw.strip() if not in_code or raw.strip() == "```" else "```")
                continue
            if in_code:
                out.append(raw.rstrip())
                continue
            line = raw.rstrip()
            s = line.strip()
            if re.match(r"^\|.*\|$", s) and not re.match(r"^\|[\s:\-|]+\|$", s):
                self.warn.append("a table was found - the site can't display tables; rewrite it as bullets")
            if re.match(r"^\|[\s:\-|]+\|$", s):
                continue
            if re.fullmatch(r"-{3,}", s):            # horizontal rule
                continue
            if s and len(s) <= 4 and not re.search(r"[A-Za-z0-9]", s):   # Notion callout icon
                continue
            # images:  ![alt](path)   (possibly several on a line)
            def img(m):
                alt, ref = m.group(1), m.group(2).strip()
                if re.match(r"^https?://", ref):
                    return f"![{alt}]({ref})"
                f = self.copy(ref)
                if not f:
                    return ""
                cap = "" if re.search(r"\.(png|jpe?g|gif|webp)$|^(image|untitled)\b", alt, re.I) else alt
                return f"![{cap}]({f})"
            s2 = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", img, s)
            if s2 != s:
                out.append(s2)
                continue
            # a link on its own line: embed (youtube/vimeo, local video/image) or offer the file as a download
            m = re.fullmatch(r"\[([^\]]*)\]\(([^)]+)\)", s)
            if m:
                label, ref = m.group(1), m.group(2).strip()
                if EMBED.match(ref):
                    out.append(ref); continue
                if not re.match(r"^https?://", ref):
                    f = self.copy(ref)
                    if f and Path(f).suffix.lower() in VID | IMG:
                        out.append(f"![]({f})")
                    elif f:
                        out.append(f"- [{label or f}]({f})")
                    continue
            if EMBED.match(s):
                out.append(s); continue
            # inline links to local files: copy the file and keep the link
            def local_link(m):
                f = self.copy(m.group(2))
                return f"[{m.group(1)}]({f})" if f else m.group(1)
            s = re.sub(r"\[([^\]]+)\]\((?!https?://|mailto:)([^)]+)\)", local_link, s)
            s = re.sub(r"^(\s*)\u2022\s*", r"\1- ", s)
            out.append(s)
        text = "\n".join(out)
        return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def clean_dirname(md):
    return md.stem


def next_order():
    nums = []
    for md in PROJECTS.glob("[!_]*/project.md"):
        m = re.search(r"^order:\s*(\d+)", md.read_text(encoding="utf-8-sig"), re.M)
        if m:
            nums.append(int(m.group(1)))
    return max(nums, default=0) + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="Notion export .zip or unzipped folder")
    ap.add_argument("--only", help="only import pages whose title contains this text")
    ap.add_argument("--list", action="store_true", help="list pages and exit")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--subpages", action="store_true", help="import nested subpages as separate projects")
    a = ap.parse_args()

    src = Path(a.source)
    if not src.exists():
        sys.exit(f"Not found: {src}")
    tmp = None
    if src.suffix.lower() == ".zip":
        tmp = Path(tempfile.mkdtemp(prefix="notion-"))
        safe_extract(src, tmp)
        base = tmp
    else:
        base = src

    try:
        pages = find_pages(base, a.subpages)
        if not pages:
            sys.exit("No .md pages found - was the export Markdown & CSV?")
        rows = []
        for md in pages:
            t, props, body = parse_page(md.read_text(encoding="utf-8-sig"))
            rows.append((md, t or clean_name(md.stem), props, body))
        if a.only:
            rows = [r for r in rows if a.only.lower() in r[1].lower()]
        if a.list:
            for md, t, _, body in rows:
                print(f"  {t}   ({len(body)} chars)")
            return

        order = next_order()
        for md, title, props, body in rows:
            slug = slugify(title)
            dest = PROJECTS / slug
            if dest.exists():
                print(f"- SKIP {title}: projects/{slug} already exists (delete it to re-import)")
                continue
            imp = Importer(md, dest, a.dry_run)
            text = imp.convert(body)
            first_para = next((p.strip() for p in re.split(r"\n\s*\n", text)
                               if p.strip() and not p.lstrip().startswith(("#", "!", "-", "http"))), "")
            first_para = re.sub(r"[*`_]|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", first_para)
            summary = props.get("summary") or props.get("description") or (
                (first_para[:157].rsplit(" ", 1)[0] + "...") if len(first_para) > 160 else first_para)
            m_year = re.search(r"20\d\d", props.get("date", "") + " " + props.get("created", ""))
            year = props.get("year") or (m_year.group(0) if m_year else "")
            tags = props.get("tags") or props.get("tech") or props.get("skills") or ""
            front = ["---", f"title: {title}", f"year: {year}",
                     f"summary: {summary}", f"tags: {tags}", f"order: {order}", "---", "",
                     text]
            if not text.lstrip().startswith("#"):
                front[-1] = "## Overview\n\n" + text
            print(f"+ {title}  ->  projects/{slug}/   ({len(imp.copied)} files)")
            for w in sorted(set(imp.warn)):
                print(f"    ! {w}")
            if not summary or not tags or not year:
                print("    ? fill in:", ", ".join(k for k, v in (("summary", summary), ("tags", tags), ("year", year)) if not v))
            if not a.dry_run:
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "project.md").write_text("\n".join(front), encoding="utf-8")
                try:
                    from optimize import optimize_folder
                    optimize_folder(dest, quiet=True)
                except ImportError:
                    pass
            order += 1
        if not a.dry_run:
            print("\nNext: review each project.md (summary / tags / year), then double-click update.bat")
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
