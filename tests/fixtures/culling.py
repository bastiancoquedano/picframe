from PIL import Image


def jpeg(path, index=0, orientation=1):
    im = Image.new("RGB", (180, 300), (110, 90, 60))
    ex = Image.Exif()
    ex[274] = orientation
    ex[306] = "2026:12:20 08:30:00"
    ex[37520] = f"{index:03}"
    im.save(path, exif=ex)
    return path


def burst(root, count=5):
    return [jpeg(root / f"{i:04}.jpg", i) for i in range(count)]


def trio():
    return [("open",) * 3, ("closed", "open", "open"), ("open", "closed", "closed")]


def entries(count=2900):
    return [f"{i:04}.jpg" for i in range(count)]
