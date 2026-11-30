"""Dashboard interativo do histórico climático de Aracaju."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent
st.set_page_config(page_title="Clima em Aracaju", layout="wide")
st.title("Clima em Aracaju")
st.caption("Estudo descritivo com dados de reanálise ERA5 · Open-Meteo")
mensal = pd.read_csv(BASE / "dados" / "mensal.csv")
anos = sorted(mensal["ano"].unique())
inicio, fim = st.slider("Período analisado", int(anos[0]), int(anos[-1]), (int(anos[0]), int(anos[-1])))
recorte = mensal[mensal["ano"].between(inicio, fim)]
colunas = st.columns(3)
colunas[0].metric("Precipitação acumulada", f'{recorte["precipitacao_mm"].sum():.1f} mm')
colunas[1].metric("Dias com precipitação ≥ 1 mm", int(recorte["dias_chuvosos"].sum()))
maxima = (recorte["temp_max_media_c"] * recorte["dias"]).sum() / recorte["dias"].sum()
colunas[2].metric("Média das máximas diárias", f"{maxima:.1f} °C")
perfil = recorte.groupby("mes").agg(
    chuva=("precipitacao_mm", "mean"),
    maxima=("temp_max_media_c", "mean"),
    minima=("temp_min_media_c", "mean"),
)
meses = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()
perfil["mes"] = meses
eixo_mes = alt.X("mes:O", sort=meses, title=None)
chuva, temperatura = st.columns(2)
with chuva:
    st.subheader("Precipitação mensal média (mm)")
    barras = alt.Chart(perfil).mark_bar(color="#176b87").encode(
        x=eixo_mes, y=alt.Y("chuva:Q", title="mm"),
        tooltip=[alt.Tooltip("mes:O", title="Mês"), alt.Tooltip("chuva:Q", title="mm", format=".1f")],
    )
    st.altair_chart(barras)
with temperatura:
    st.subheader("Temperaturas médias por mês (°C)")
    temperaturas = perfil.rename(columns={"maxima": "Máximas", "minima": "Mínimas"}).melt(
        id_vars="mes", value_vars=["Máximas", "Mínimas"], var_name="série", value_name="temperatura",
    )
    linhas = alt.Chart(temperaturas).mark_line(point=True).encode(
        x=eixo_mes, y=alt.Y("temperatura:Q", title="°C", scale=alt.Scale(zero=False)),
        color=alt.Color("série:N", title=None, scale=alt.Scale(domain=["Máximas", "Mínimas"], range=["#b94532", "#216886"])),
        tooltip=["mes", "série", alt.Tooltip("temperatura:Q", title="°C", format=".1f")],
    )
    st.altair_chart(linhas)
st.download_button("Baixar o recorte mensal em CSV", recorte.to_csv(index=False), "clima-aracaju-mensal.csv", "text/csv")
st.caption("Os indicadores representam estimativas de uma célula de reanálise e variam com o ano selecionado.")
