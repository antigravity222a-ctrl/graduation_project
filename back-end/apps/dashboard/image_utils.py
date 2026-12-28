import io
import os
from typing import Optional

from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

SKIP_CONVERSION_EXTENSIONS = {'.svg', '.pdf'}


def _get_stem(filename: Optional[str], default_stem: str = 'image') -> str:
    base = os.path.basename(filename or '')
    stem = os.path.splitext(base)[0].strip()
    return stem or default_stem


def convert_image_to_webp(
    uploaded_file,
    max_dim: int = 1400,
    quality: int = 82,
    default_stem: str = 'image',
    original_name: Optional[str] = None,
    skip_if_webp_within_max: bool = False,
) -> Optional[ContentFile]:
    """Convert any uploaded raster image to WebP (preserving transparency & EXIF orientation).

    Returns a ContentFile ending in `.webp`, or `None` if the file should be kept as-is
    (e.g. non-raster SVG/PDF, or already WebP within max_dim when skip_if_webp_within_max=True).
    """
    filename = original_name or getattr(uploaded_file, 'name', '') or ''
    ext = os.path.splitext(filename)[1].lower()
    if ext in SKIP_CONVERSION_EXTENSIONS:
        return None

    pos = None
    try:
        pos = uploaded_file.tell()
    except Exception:
        pass

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            if (
                skip_if_webp_within_max
                and ext == '.webp'
                and img.format == 'WEBP'
                and img.width <= max_dim
                and img.height <= max_dim
            ):
                return None

            img = ImageOps.exif_transpose(img)
            if img.width > max_dim or img.height > max_dim:
                img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

            has_alpha = (
                img.mode in ('RGBA', 'LA')
                or (img.mode == 'P' and 'transparency' in img.info)
            )
            if has_alpha:
                img = img.convert('RGBA')
            elif img.mode != 'RGB':
                img = img.convert('RGB')

            buffer = io.BytesIO()
            img.save(buffer, format='WEBP', quality=quality, method=4)
            stem = _get_stem(filename, default_stem=default_stem)
            return ContentFile(buffer.getvalue(), name=f'{stem}.webp')
    except (UnidentifiedImageError, OSError):
        return None
    finally:
        if pos is not None:
            try:
                uploaded_file.seek(pos)
            except Exception:
                pass


def convert_field_to_webp(
    field_file,
    max_dim: int = 1400,
    quality: int = 82,
    default_stem: str = 'image',
) -> None:
    """Convert an uncommitted Django FileField/ImageField value to WebP in-place before model save."""
    if not field_file or getattr(field_file, '_committed', True):
        return
    raw_file = getattr(field_file, 'file', None)
    if raw_file is None:
        return
    converted = convert_image_to_webp(
        raw_file,
        max_dim=max_dim,
        quality=quality,
        default_stem=default_stem,
        original_name=field_file.name,
        skip_if_webp_within_max=True,
    )
    if converted is not None:
        field_file.save(converted.name, converted, save=False)


def compress_product_image(uploaded_file, max_dim: int = 1200, quality: int = 82) -> ContentFile:
    """Resize and compress an uploaded product image to lightweight WebP."""
    converted = convert_image_to_webp(
        uploaded_file,
        max_dim=max_dim,
        quality=quality,
        default_stem='product',
        skip_if_webp_within_max=False,
    )
    if converted is None:
        raise ValueError('الملف المرفوع ليس صورة صالحة للتحويل إلى WebP.')
    return converted
