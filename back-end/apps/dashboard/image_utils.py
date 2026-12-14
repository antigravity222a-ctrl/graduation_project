import io
import os
from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def compress_product_image(uploaded_file, max_dim: int = 1200, quality: int = 82) -> ContentFile:
    """Resize and compress an uploaded product image to lightweight WebP."""
    uploaded_file.seek(0)
    with Image.open(uploaded_file) as img:
        img = ImageOps.exif_transpose(img)
        if img.width > max_dim or img.height > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        has_alpha = img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info)
        if has_alpha:
            img = img.convert('RGBA')
        elif img.mode != 'RGB':
            img = img.convert('RGB')

        buffer = io.BytesIO()
        img.save(buffer, format='WEBP', quality=quality, method=4)
        stem = os.path.splitext(os.path.basename(uploaded_file.name or 'product'))[0] or 'product'
        return ContentFile(buffer.getvalue(), name=f'{stem}.webp')
