from dataclasses import dataclass
import io
import warnings

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from config.settings import MAX_BYTES, MAX_PIXELS


@dataclass
class PreparedImage:
    tensor: np.ndarray
    preview: bytes
    width: int
    height: int
    format: str
    file_bytes: int


def prepare_image(blob: bytes) -> PreparedImage:
    if not blob:
        raise ValueError("Berkas kosong. Pilih foto buah kakao.")
    if len(blob) > MAX_BYTES:
        raise ValueError("Ukuran berkas melebihi 8 MB. Gunakan gambar yang lebih kecil.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(blob), formats=["JPEG", "PNG", "WEBP"]) as source:
                if source.width * source.height > MAX_PIXELS:
                    raise ValueError("Resolusi melebihi 20 megapiksel. Perkecil resolusi gambar.")
                if getattr(source, "is_animated", False):
                    raise ValueError("Gunakan satu foto diam, bukan gambar animasi.")
                fmt = source.format
                source.verify()
            with Image.open(io.BytesIO(blob)) as source:
                photo = ImageOps.exif_transpose(source).convert("RGB")
        width, height = photo.size
        # Exact exported notebook preprocessing; normalization happens once.
        resized = photo.resize((224, 224), Image.Resampling.BILINEAR)
        tensor = np.asarray(resized, dtype=np.float32)[None] / np.float32(127.5) - np.float32(1)
        photo.thumbnail((1000, 850))
        photo.info.clear()
        output = io.BytesIO()
        photo.save(output, format="JPEG", quality=88)
        return PreparedImage(tensor, output.getvalue(), width, height, fmt, len(blob))
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as error:
        raise ValueError("Gambar rusak atau tidak didukung. Gunakan JPG, JPEG, PNG, atau WebP yang valid.") from error
