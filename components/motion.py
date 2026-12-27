"""One disposable enhancement controller, scoped to KakaoScan-owned markup."""
import json
import streamlit as st
from config.settings import ROOT


def activate_motion(route: str) -> None:
    script=(ROOT/"components/motion.js").read_text(encoding="utf-8")
    render_id=st.session_state.get("ui_render_id",0)+1
    st.session_state.ui_render_id=render_id
    state={"route":route,"renderId":render_id,"focusTarget":st.session_state.pop("ui_focus_target",None)}
    with st.container(key="motion_mount"):
        st.html('<span class="motion-controller-marker" hidden aria-hidden="true"></span><script>'+script.replace("__STATE__",json.dumps(state,ensure_ascii=False))+'</script>',unsafe_allow_javascript=True)
