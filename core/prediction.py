from datetime import datetime
import time
from uuid import uuid4

from core.images import PreparedImage
from core.model import CocoaModel


def predict(image: PreparedImage, filename: str, source: str, model: CocoaModel) -> dict:
    start = time.perf_counter()
    features = model.features(image.tensor)
    label, scores = model.classify_features(features)
    seconds = time.perf_counter() - start
    return dict(id=uuid4().hex[:12], filename=filename, source=source,
                checked_at=datetime.now().astimezone().isoformat(timespec="seconds"),
                label=label, scores=scores, seconds=seconds, preview=image.preview,
                width=image.width, height=image.height, format=image.format,
                file_bytes=image.file_bytes, model=model.info["model"], runtime=model.runtime,
                model_sha256=model.info["sha256"]["mobilenetv2.tflite"])
