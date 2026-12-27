from streamlit.testing.v1 import AppTest
from config.settings import ROOT


def test_six_pages_and_real_sample_flow():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=120).run()
    assert not app.exception and not app.error
    for page in ["Edukasi Kakao","Riwayat Deteksi","Evaluasi Model","Tentang Kami","Deteksi Buah"]:
        app.button(key="nav_"+page).click().run()
        assert not app.exception and not app.error, page
    app.radio(key="source_mode").set_value("Kamera").run()
    assert not app.exception and not app.error
    app.radio(key="source_mode").set_value("Contoh Dataset").run()
    for index,label in enumerate(["black_pod_rot","healthy","pod_borer"]):
        app.button(key="sample_pick_"+label).click().run()
        app.button(key="run_prediction").click().run()
        assert not app.exception and not app.error
        assert app.session_state["result"]["source"]=="Contoh Dataset"
        if index==0:
            app.button(key="nav_Riwayat Deteksi").click().run()
            assert not app.selectbox and not app.text_input
            assert not any((button.key or "").startswith("open_") for button in app.button)
            app.button(key="nav_Deteksi Buah").click().run()
    assert len(app.session_state["history"])==3
    result_id=app.session_state["result"]["id"]
    app.button(key="view_result").click().run()
    assert app.session_state["result"]["id"]==result_id
    assert len(app.session_state["history"])==3
    app.button(key="nav_Edukasi Kakao").click().run()
    app.button(key="nav_Deteksi Buah").click().run()
    assert app.radio(key="source_mode").value=="Contoh Dataset"
    assert app.session_state["result"]["id"]==result_id
    assert len(app.session_state["history"])==3
    next(button for button in app.button if button.label=="Hapus hasil di layar").click().run()
    assert app.session_state["result"] is None and len(app.session_state["history"])==3
    app.button(key="nav_Riwayat Deteksi").click().run()
    assert not app.exception and not app.error
    assert not app.text_input and not app.selectbox
    assert "3 dari 3 pemeriksaan" in [widget.value for widget in app.caption]
    next(button for button in app.button if button.label=="Hapus pemeriksaan ini").click().run()
    assert len(app.session_state["history"])==2
    next(button for button in app.button if button.label=="Ya, hapus semua").click().run()
    assert len(app.session_state["history"])==0


def test_direct_education_choices_and_home_links():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=120).run()
    app.button(key="home_condition_pod_borer").click().run()
    assert app.session_state["route"]=="Edukasi Kakao"
    assert app.session_state["education_detail"]=="pod_borer"
    assert not app.text_input and not app.selectbox
    for label in ["healthy","black_pod_rot","pod_borer"]:
        app.button(key="learn_"+label).click().run()
        assert app.session_state["education_detail"]==label
        assert not app.exception and not app.error
    assert not any("Sumber bacaan" in widget.value or "icco.org" in widget.value for widget in app.markdown)
    app.button(key="footer_Deteksi Buah").click().run()
    assert app.session_state["route"]=="Deteksi Buah"


def test_history_tools_only_when_needed_and_noneditable_choices(model):
    from core.images import prepare_image
    from core.prediction import predict
    from config.settings import SAMPLE_DIR
    prepared=prepare_image((SAMPLE_DIR/"healthy.jpg").read_bytes())
    records=[predict(prepared,f"foto-{index}.jpg","Contoh Dataset",model) for index in range(6)]
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=120).run()
    app.session_state["history"]=records[:1]
    app.button(key="mobile_nav_Riwayat Deteksi").click().run()
    assert not app.selectbox and not app.text_input
    assert "1 dari 1 pemeriksaan" in [widget.value for widget in app.caption]
    app.session_state["history"]=records
    app.run()
    assert len(app.text_input)==1 and not app.selectbox
    app.text_input(key="history_search").set_value("foto-1.jpg").run()
    assert "1 dari 6 pemeriksaan" in [widget.value for widget in app.caption]
    app.text_input(key="history_search").set_value("tidak-ditemukan").run()
    assert "0 dari 6 pemeriksaan" in [widget.value for widget in app.caption]
    app.text_input(key="history_search").set_value("").run()
    app.radio(key="history_filter").set_value("pod_borer").run()
    assert "0 dari 6 pemeriksaan" in [widget.value for widget in app.caption]
    app.radio(key="history_filter").set_value("Semua").run()
    app.button(key="open_"+records[2]["id"]).click().run()
    assert app.session_state["history_detail_id"]==records[2]["id"]
    assert len(app.session_state["history"])==6
    app.button(key="nav_Evaluasi Model").click().run()
    assert not app.selectbox
    for model_name in app.radio(key="evaluation_model").options:
        app.radio(key="evaluation_model").set_value(model_name).run()
        assert not app.exception and not app.error
    assert app.radio(key="training_stage")
