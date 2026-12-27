import ast
import hashlib
import io
import zipfile
import runpy
import numpy as np
from PIL import Image,ImageOps
from config.settings import ROOT, SAMPLE_DIR, CLASSES, MODEL_DIR
from core.images import prepare_image
from core.prediction import predict


def reference_export():
    with zipfile.ZipFile(ROOT/"KakaoScan_Streamlit_20261223_015147_898698.zip") as archive:
        source=archive.read("prediksi.py").decode("utf-8")
    nodes=[node for node in ast.parse(source).body if isinstance(node,ast.FunctionDef) and node.name in ("siapkan_foto","compute_svm_scores")]
    scope={"np":np,"io":io,"Image":Image,"ImageOps":ImageOps}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"original_zip/prediksi.py","exec"),scope)
    return scope


def test_zip_model_files_unchanged():
    with zipfile.ZipFile(ROOT/"KakaoScan_Streamlit_20261223_015147_898698.zip") as archive:
        for name in ["mobilenetv2.tflite","svm.npz","metadata.json"]:
            assert (MODEL_DIR/name).read_bytes()==archive.read("model/"+name)


def test_real_photos_match_original_zip_pipeline(model,tmp_path):
    original=reference_export()
    reference=tmp_path/"zip_reference"
    (reference/"model").mkdir(parents=True)
    with zipfile.ZipFile(ROOT/"KakaoScan_Streamlit_20261223_015147_898698.zip") as archive:
        for name in ["prediksi.py","model/mobilenetv2.tflite","model/svm.npz","model/metadata.json"]:
            (reference/name).write_bytes(archive.read(name))
    original_model=runpy.run_path(str(reference/"prediksi.py"))["ModelKakao"]()
    for label in CLASSES:
        blob=(SAMPLE_DIR/f"{label}.jpg").read_bytes()
        prepared=prepare_image(blob)
        _,tensor=original["siapkan_foto"](blob)
        np.testing.assert_array_equal(prepared.tensor,tensor)
        features=model.features(tensor)
        index,scores=original["compute_svm_scores"](features[0],model.params)
        result=predict(prepared,f"{label}.jpg","Contoh Dataset",model)
        assert result["label"]==CLASSES[index]
        np.testing.assert_allclose(list(result["scores"].values()),scores,atol=1e-12,rtol=0)
        original_label,original_scores=original_model.klasifikasi(tensor)
        assert result["label"]==original_label
        np.testing.assert_allclose(list(result["scores"].values()),list(original_scores.values()),atol=1e-10,rtol=0)
        assert result["seconds"]>0 and len(result["scores"])==3


def test_svm_scores_match_export_on_additional_features(model):
    original=reference_export()
    for features in np.random.default_rng(42).normal(size=(12,1280)).astype(np.float32):
        index,scores=original["compute_svm_scores"](features,model.params)
        label,actual=model.classify_features(features)
        assert label==CLASSES[index]
        np.testing.assert_allclose(list(actual.values()),scores,atol=1e-12,rtol=0)
