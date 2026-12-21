#!/usr/bin/env python3
"""
Shrinks oversized photos in projects/ (and me.JPG) so pages load fast.

  python optimize.py            optimize everything
  python optimize.py <folder>   optimize one folder

What it does (safe to re-run; files that are already small are skipped):
  - photos larger than MAX_EDGE px on the long side are scaled down
  - JPEGs are re-saved at JPEG_QUALITY (and rotated upright from EXIF data)
  - PNGs are resized and losslessly re-compressed (kept as PNG so schematics stay sharp)
  - videos are NOT touched; ones that are too big are listed so you can put
    them on YouTube (unlisted is fine) and paste the link in project.md instead

Originals are not backed up here, but anything that was already committed to git
can be restored with:  git checkout HEAD -- <path>
"""
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is needed:  pip install pillow")

ROOT = Path(__file__).parent
MAX_EDGE = 1600            # px, long side
JPEG_QUALITY = 82
SKIP_BELOW = 350 * 1024    # leave files under ~350 KB alone unless they are huge in pixels
BIG_VIDEO = 20 * 1024 * 1024
VIDEO_EXT = {".mp4", ".mov", ".webm", ".m4v"}
IMG_EXT = {".jpg", ".jpeg", ".png"}


def optimize_file(path):
    """Returns (bytes_before, bytes_after) — equal if the file was left alone."""
    before = path.stat().st_size
    try:
        with Image.open(path) as im:
            im.load()
            fmt = im.format
            w, h = im.size
            if before < SKIP_BELOW and max(w, h) <= MAX_EDGE:
                return before, before
            exif_fixed = ImageOps.exif_transpose(im)
            img = exif_fixed if exif_fixed is not None else im
            if max(img.size) > MAX_EDGE:
                img = img.copy()
                img.thumbnail((MAX_EDGE, MAX_EDGE), Image.LANCZOS)
            tmp = path.with_name(path.name + ".tmp")
            if fmt == "JPEG":
                img.convert("RGB").save(tmp, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
            elif fmt == "PNG":
                img.save(tmp, "PNG", optimize=True)
            else:
                return before, before
        after = tmp.stat().st_size
        # only keep the result if it really helps - avoids re-compressing the same photo on every run
        if after < before * 0.9:
            tmp.replace(path)
            return before, after
        tmp.unlink()
        return before, before
    except Exception as e:  # corrupt / unsupported file: leave it, but say so
        print(f"  ! could not process {path.name}: {e}")
        return before, before


def optimize_folder(folder, quiet=False):
    saved, oversized_videos = 0, []
    for f in sorted(Path(folder).rglob("*")):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        if ext in IMG_EXT:
            b, a = optimize_file(f)
            if a < b:
                saved += b - a
                if not quiet:
                    print(f"  {f.relative_to(ROOT)}: {b/1024:.0f} KB -> {a/1024:.0f} KB")
        elif ext in VIDEO_EXT and f.stat().st_size > BIG_VIDEO:
            oversized_videos.append(f)
    return saved, oversized_videos


def main():
    targets = [Path(a).resolve() for a in sys.argv[1:]] or [ROOT / "projects"]
    total, videos = 0, []
    for t in targets:
        if t.exists():
            s, v = optimize_folder(t)
            total += s
            videos += v
    if len(sys.argv) == 1:
        me = ROOT / "me.JPG"
        if me.exists():
            b, a = optimize_file(me)
            if a < b:
                total += b - a
                print(f"  me.JPG: {b/1024:.0f} KB -> {a/1024:.0f} KB")
    print(f"Saved {total/1024/1024:.1f} MB.")
    if videos:
        print("\nThese videos are large - consider uploading to YouTube (unlisted) and pasting the link into project.md:")
        for v in videos:
            print(f"  {v.relative_to(ROOT)}  ({v.stat().st_size/1024/1024:.0f} MB)")


if __name__ == "__main__":
    main()
