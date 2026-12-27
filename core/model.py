"""Load only the user-selected ZIP artifacts, with the exported SVM calculation."""
from threading import Lock
import hashlib

import numpy as np

from config.settings import MODEL_DIR, CLASSES, read_json


class CocoaModel:
    def __init__(self) -> None:
        self.info = read_json(MODEL_DIR / "metadata.json")
        if self.info["kelas"] != CLASSES or self.info["ukuran"] != [224, 224]:
            raise ValueError("Konfigurasi kelas atau ukuran model tidak sesuai.")
        for name, expected in self.info["sha256"].items():
            with (MODEL_DIR / name).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError(f"Artefak model berubah: {name}")
        with np.load(MODEL_DIR / "svm.npz", allow_pickle=False) as data:
            self.params = dict(data)
        p = self.params
        if (p["rata"].shape != (1280,) or p["skala"].shape != (1280,)
                or p["vektor"].ndim != 2 or p["vektor"].shape[1] != 1280
                or p["bobot"].shape != (3, len(p["vektor"])) or p["bias"].shape != (3,)
                or p["kernel"].item() != "rbf" or p["gamma"].item() <= 0
                or np.any(p["skala"] <= 0)):
            raise ValueError("Parameter SVM tidak sesuai dengan paket ZIP.")
        if not all(np.isfinite(a).all() for a in p.values() if a.dtype.kind in "fiu"):
            raise ValueError("Parameter model mengandung nilai tidak valid.")
        try:
            from ai_edge_litert.interpreter import Interpreter
            self.runtime = "LiteRT"
        except ImportError:
            from tensorflow.lite.python.interpreter import Interpreter
            self.runtime = "TensorFlow Lite"
        self.net = Interpreter(model_path=str(MODEL_DIR / "mobilenetv2.tflite"), num_threads=1)
        self.net.allocate_tensors()
        inp, out = self.net.get_input_details()[0], self.net.get_output_details()[0]
        if tuple(inp["shape"]) != (1, 224, 224, 3) or inp["dtype"] != np.float32:
            raise ValueError("Input backbone tidak sesuai.")
        if tuple(out["shape"]) != (1, 1280) or out["dtype"] != np.float32:
            raise ValueError("Dimensi fitur backbone tidak sesuai.")
        self.input_index, self.output_index = inp["index"], out["index"]
        self.lock = Lock()

    def features(self, tensor: np.ndarray) -> np.ndarray:
        if tensor.shape != (1, 224, 224, 3) or tensor.dtype != np.float32:
            raise ValueError("Tensor citra tidak sesuai.")
        with self.lock:
            self.net.set_tensor(self.input_index, tensor)
            self.net.invoke()
            features = self.net.get_tensor(self.output_index)
        if not np.isfinite(features).all():
            raise ValueError("Fitur backbone tidak valid.")
        return features

    def classify_features(self, features: np.ndarray) -> tuple[str, dict[str, float]]:
        p = self.params
        x = np.asarray(features, dtype=np.float32).reshape(1280).copy()
        # Retain float32 in-place scaler rounding used by the original export.
        x -= p["rata"]
        x /= p["skala"]
        distance = np.sum((p["vektor"] - x) ** 2, axis=1)
        margin = p["bobot"] @ np.exp(-p["gamma"] * distance) + p["bias"]
        votes, rank_votes, total = np.zeros((3, 3))
        for value, (i, j) in zip(margin, [(0, 1), (0, 2), (1, 2)]):
            votes[i if value > 0 else j] += 1
            rank_votes[i if value >= 0 else j] += 1
            total[i] += value
            total[j] -= value
        scores = rank_votes + total / (3 * (np.abs(total) + 1))
        if not np.isfinite(scores).all():
            raise ValueError("Skor SVM tidak valid.")
        return CLASSES[int(votes.argmax())], dict(zip(CLASSES, map(float, scores)))
