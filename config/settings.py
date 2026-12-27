from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "artifacts/models/kakaoscan_zip"
SAMPLE_DIR = ROOT / "data/samples"
EVIDENCE_DIR = ROOT / "artifacts/evaluation/notebook_evidence"
MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 20_000_000
CLASSES = ["black_pod_rot", "healthy", "pod_borer"]
NAMES = {"black_pod_rot": "Black Pod Rot", "healthy": "Healthy", "pod_borer": "Pod Borer"}
COLORS = {"black_pod_rot": "#B74637", "healthy": "#315C3B", "pod_borer": "#BD752A"}
LIMITATION = "Hasil merupakan bantuan identifikasi awal berdasarkan citra, bukan pengganti pemeriksaan ahli pertanian. Model selalu memilih satu dari tiga kelas, termasuk pada objek di luar kakao."


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def research() -> dict:
    return read_json(ROOT / "artifacts/evaluation/research_summary.json")


def education() -> dict:
    return read_json(ROOT / "config/education.json")
