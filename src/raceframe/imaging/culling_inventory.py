from datetime import UTC, datetime
from hashlib import file_digest

from PIL import Image

from raceframe.imaging.discovery import open_input


def capture_time(exif):
    nested = exif.get_ifd(34665) if 34665 in exif else {}
    for date, sub in [(36867, 37521), (306, 37520)]:
        value = nested.get(date, exif.get(date))
        if not value:
            continue
        try:
            base = datetime.strptime(value, "%Y:%m:%d %H:%M:%S").replace(tzinfo=UTC)
            fraction = str(nested.get(sub, exif.get(sub, "0"))).strip()
            return base.timestamp() + float("0." + fraction) if fraction.isdigit() else None
        except (ValueError, TypeError):
            continue
    return None


def inspect(root, row, *, headers_only=False):
    with open_input(root, row.item) as stream:
        if not headers_only:
            row.sha = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        with Image.open(stream, formats=["JPEG"]) as im:
            ex = im.getexif()
            row.time = capture_time(ex)
            row.size = im.size[::-1] if ex.get(274, 1) in (5, 6, 7, 8) else im.size
            if not headers_only:
                im.load()
    row.change("conservar", "Inventariada")
