import csv
import io
from pypdf import PdfReader
from config.settings import SAMPLE_DIR
from core.images import prepare_image
from core.prediction import predict
from services.history import initialize,save_result,reset_input,remove_result,clear_history
from services.reports import result_pdf,results_csv


def test_history_reset_delete_and_export(model):
    state={};initialize(state)
    result=predict(prepare_image((SAMPLE_DIR/"healthy.jpg").read_bytes()),"healthy.jpg","Contoh Dataset",model)
    save_result(state,result);save_result(state,result)
    assert len(state["history"])==1
    reset_input(state)
    assert state["result"] is None and len(state["history"])==1
    rows=list(csv.DictReader(io.StringIO(results_csv(state["history"]).decode("utf-8-sig"))))
    assert rows[0]["label"]==result["label"] and rows[0]["filename"]=="healthy.jpg"
    assert float(rows[0]["score_healthy"])==result["scores"]["healthy"]
    pdf=result_pdf(result)
    doc=PdfReader(io.BytesIO(pdf));text="\n".join(page.extract_text() for page in doc.pages)
    assert "healthy.jpg" in text and result["label"] in text and result["id"] in text
    assert "Referensi" in text and "ICCO" in text
    assert len(doc.pages)<=2 and len(doc.pages[0].images)>=1
    remove_result(state,result["id"]);assert state["history"]==[]
    save_result(state,result);clear_history(state);assert state["history"]==[]


def test_csv_neutralizes_formula_filename(model):
    result=predict(prepare_image((SAMPLE_DIR/"healthy.jpg").read_bytes()),"=SUM(1,1).jpg","Unggahan",model)
    rows=list(csv.DictReader(io.StringIO(results_csv([result]).decode("utf-8-sig"))))
    assert rows[0]["filename"].startswith("'=")
