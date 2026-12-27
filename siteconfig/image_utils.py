"""Reusable Pillow image processing, slug generation, and file helpers."""

from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, ImageOps


def optimize_image_field(
    field_file,
    *,
    max_size=(1400, 1400),
    quality=86,
    max_bytes_for_reencode=220_000,
):
    """Safely optimize an ImageField value in-place before model save.

    - Applies EXIF orientation so phone-uploaded portraits are never sideways.
    - Resizes oversized images proportionally with LANCZOS resampling.
    - Preserves alpha transparency for PNG/WebP; converts JPEG inputs cleanly to RGB.
    - Avoids re-encoding already-small, properly-sized files unnecessarily.
    """
    if not field_file or getattr(field_file, "_committed", True):
        return

    try:
        field_file.seek(0)
        raw_bytes = field_file.read()
        if not raw_bytes:
            return
        with Image.open(BytesIO(raw_bytes)) as img:
            img_format = (img.format or "").upper()
            transposed = ImageOps.exif_transpose(img)
            orig_w, orig_h = transposed.size
            needs_resize = orig_w > max_size[0] or orig_h > max_size[1]
            needs_reencode = needs_resize or len(raw_bytes) > max_bytes_for_reencode

            if not needs_reencode:
                field_file.seek(0)
                return

            if needs_resize:
                transposed.thumbnail(max_size, Image.Resampling.LANCZOS)

            buf = BytesIO()
            name_path = Path(field_file.name)

            if img_format == "PNG" or name_path.suffix.lower() == ".png":
                if transposed.mode not in ("RGBA", "LA", "RGB"):
                    transposed = transposed.convert("RGBA")
                transposed.save(buf, format="PNG", optimize=True)
                target_name = f"{name_path.stem}.png"
            elif img_format == "WEBP" or name_path.suffix.lower() == ".webp":
                transposed.save(buf, format="WEBP", quality=quality, method=6)
                target_name = f"{name_path.stem}.webp"
            else:
                if transposed.mode in ("RGBA", "LA", "P"):
                    bg = Image.new("RGB", transposed.size, (255, 255, 255))
                    rgba = transposed.convert("RGBA")
                    bg.paste(rgba, mask=rgba.split()[-1])
                    transposed = bg
                elif transposed.mode != "RGB":
                    transposed = transposed.convert("RGB")
                transposed.save(
                    buf, format="JPEG", quality=quality, optimize=True, progressive=True
                )
                target_name = f"{name_path.stem}.jpg"

            optimized_bytes = buf.getvalue()
            if optimized_bytes and (needs_resize or len(optimized_bytes) < len(raw_bytes)):
                field_file.save(target_name, ContentFile(optimized_bytes), save=False)
            else:
                field_file.seek(0)
    except Exception:
        # Leave upload untouched if format is unsupported (e.g., SVG or corrupted test file)
        try:
            field_file.seek(0)
        except Exception:
            pass


def generate_unique_slug(model_cls, value, *, instance_pk=None, extra_filter=None, fallback="item", max_length=140):
    """Generate a collision-free slug, optionally scoped by extra_filter."""
    base = slugify(value or "")[: max_length - 6] or fallback
    slug = base
    counter = 2
    qs = model_cls.objects.all()
    if extra_filter:
        qs = qs.filter(**extra_filter)
    if instance_pk:
        qs = qs.exclude(pk=instance_pk)
    while qs.filter(slug=slug).exists():
        suffix = f"-{counter}"
        slug = f"{base[: max_length - len(suffix)]}{suffix}"
        counter += 1
    return slug


def format_file_size(file_field):
    """Return a human-readable file size string, or empty string if unavailable."""
    if not file_field:
        return ""
    try:
        size = file_field.size
    except Exception:
        return ""
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size / (1024 * 1024):.1f} MB"
