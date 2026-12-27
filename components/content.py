"""Product copy; the source material used by PDF reports stays unchanged."""
from config.settings import education, NAMES

SOURCE_NAMES = {"Contoh Dataset": "Contoh gambar", "Unggahan": "Unggahan foto", "Kamera": "Kamera"}


def web_education() -> dict:
    updates = {
        "healthy": {
            "status": "Permukaan buah tampak sehat",
            "description": "Pada kondisi Healthy, permukaan buah tampak utuh tanpa kerusakan yang jelas. Periksa juga bagian dalamnya untuk memastikan kondisinya.",
            "cause": "Permukaan yang tampak sehat belum memastikan buah bebas dari hama atau penyakit.",
            "signs": ["Tidak ada bercak busuk yang meluas pada kulit buah.","Pada foto, tidak terlihat lubang atau kerusakan yang jelas."],
            "actions": ["Periksa sisi buah yang belum terlihat pada foto.","Jaga kebersihan kebun, pangkas tanaman, dan lakukan panen secara teratur."],
            "prevention": ["Jaga saluran air tetap lancar dan rawat tanah di sekitar tanaman.","Pantau perubahan pada buah bersama penyuluh pertanian."],
        },
        "black_pod_rot": {
            "status": "Tampak gejala pembusukan pada buah",
            "description": "Black Pod Rot ditandai bercak cokelat gelap yang meluas pada kulit buah. Penyakit ini berkaitan dengan Phytophthora; jenis patogennya belum dapat dipastikan dari foto saja.",
            "cause": "Kondisi lembap, percikan air, dan aliran udara yang terhambat dapat membantu penyakit menyebar.",
            "actions": ["Minta penyuluh memeriksa buah dan tanaman di sekitarnya.","Bersihkan kebun dan tangani buah yang terinfeksi sesuai panduan setempat."],
            "prevention": ["Jaga saluran air tetap lancar dan pangkas tajuk agar udara mengalir.","Periksa kebun secara teratur dan singkirkan sumber infeksi."],
        },
        "pod_borer": {
            "status": "Tampak gejala serangan penggerek buah",
            "description": "Pod Borer adalah serangan penggerek buah kakao, Conopomorpha cramerella. Larvanya merusak bagian dalam buah, sehingga sebagian gejala tidak terlihat dari luar.",
            "actions": ["Periksa tanda gerekan bersama penyuluh.","Panen semua buah yang siap secara teratur dan kelola sisa buah yang terserang."],
            "prevention": ["Pangkas tajuk agar buah mudah diperiksa dan dipanen.","Lakukan pembersihan dan pemantauan bersama kebun di sekitar."],
        },
    }
    return {label: {**item, **updates[label], "name": NAMES[label]} for label, item in education().items()}
