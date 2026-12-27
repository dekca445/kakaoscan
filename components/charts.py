import altair as alt
import pandas as pd
import streamlit as st
from config.settings import CLASSES, NAMES, COLORS


def themed(chart):
    return chart.configure_view(stroke=None).configure_axis(labelFont="Inter",titleFont="Inter",labelFontSize=12,titleFontSize=12,titleFontWeight=500,labelColor="#53604D",titleColor="#53604D",domain=False,ticks=False,gridColor="#E1E5D8").configure_legend(labelFont="Inter",titleFont="Inter",labelFontSize=12,titleFontSize=12,labelColor="#53604D",titleColor="#53604D")


def decision_chart(scores: dict) -> None:
    data = pd.DataFrame([dict(kelas=NAMES[k], skor=scores[k], color=COLORS[k]) for k in CLASSES])
    low=min(0,min(scores.values()))-.4
    high=max(0,max(scores.values()))+.5
    base=alt.Chart(data).encode(
        x=alt.X("skor:Q", title=None,scale=alt.Scale(domain=[low,high]),axis=alt.Axis(grid=True,tickCount=4,labelFont="Inter",labelFontSize=12,labelColor="#53604D",domain=False,gridColor="#DDE3D4",ticks=False)),
        y=alt.Y("kelas:N", sort=[NAMES[k] for k in CLASSES], title=None),
        tooltip=[alt.Tooltip("kelas:N", title="Kelas"), alt.Tooltip("skor:Q", format=".4f", title="Decision score")],
    )
    bars=base.mark_bar(cornerRadiusEnd=3,size=14).encode(color=alt.Color("color:N",scale=None,legend=None))
    positive=base.transform_filter(alt.datum.skor>=0).mark_text(align="left",dx=8,font="Inter",fontSize=12,color="#53604D").encode(text=alt.Text("skor:Q",format=".3f"))
    negative=base.transform_filter(alt.datum.skor<0).mark_text(align="right",dx=-8,font="Inter",fontSize=12,color="#53604D").encode(text=alt.Text("skor:Q",format=".3f"))
    zero=alt.Chart(pd.DataFrame({"zero":[0]})).mark_rule(color="#BECBB0",strokeWidth=1).encode(x="zero:Q")
    chart=(bars+positive+negative+zero).properties(height=155).configure_view(stroke=None).configure_axisY(labelFont="Inter",labelFontSize=12,labelColor="#53604D",domain=False,ticks=False,labelPadding=12)
    st.altair_chart(chart,width="stretch")


def confusion_chart(matrix: list) -> None:
    data = pd.DataFrame([dict(aktual=NAMES[a], prediksi=NAMES[p], jumlah=matrix[i][j])
                         for i,a in enumerate(CLASSES) for j,p in enumerate(CLASSES)])
    base = alt.Chart(data).encode(x=alt.X("prediksi:N", title="Prediksi", sort=[NAMES[k] for k in CLASSES]),
                                  y=alt.Y("aktual:N", title="Aktual", sort=[NAMES[k] for k in CLASSES]))
    rect = base.mark_rect(cornerRadius=3).encode(color=alt.Color("jumlah:Q", scale=alt.Scale(range=["#F0F2E4", "#315C3B"]), legend=None),tooltip=["aktual", "prediksi", "jumlah"])
    text = base.mark_text(size=16).encode(text="jumlah:Q", color=alt.condition("datum.jumlah > 180", alt.value("white"), alt.value("#315C3B")))
    st.altair_chart((rect+text).properties(height=290).configure_view(stroke=None).configure_axis(labelFont="Inter",titleFont="Inter",labelFontSize=12,titleFontSize=12,titleFontWeight=500,labelColor="#53604D",titleColor="#53604D",domain=False,ticks=False), width="stretch")
