"""Valida, agrega e visualiza o histórico climático de Aracaju."""
import argparse
import calendar
import json
from pathlib import Path
from urllib.request import urlopen

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = (
    "https://archive-api.open-meteo.com/v1/archive?latitude=-10.91&longitude=-37.07"
    "&start_date=2020-01-01&end_date=2025-12-31"
    "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
    "&timezone=America%2FSao_Paulo&models=era5"
)
MONTHS = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()


def carregar(payload):
    campos = {
        "time": "data",
        "temperature_2m_max": "temp_max_c",
        "temperature_2m_min": "temp_min_c",
        "precipitation_sum": "precipitacao_mm",
    }
    unidades = payload["daily_units"]
    if [unidades[c] for c in campos if c != "time"] != ["°C", "°C", "mm"]:
        raise ValueError("Unidades diferentes das esperadas.")
    dias = pd.DataFrame({nome: payload["daily"][chave] for chave, nome in campos.items()})
    dias["data"] = pd.to_datetime(dias["data"], format="%Y-%m-%d")
    dias = dias.sort_values("data").reset_index(drop=True)
    esperado = pd.date_range("2020-01-01", "2025-12-31")
    if not pd.DatetimeIndex(dias["data"]).equals(esperado):
        raise ValueError("O recorte diário contém datas ausentes, extras ou duplicadas.")
    medidas = dias.columns.drop("data")
    dias[medidas] = dias[medidas].apply(pd.to_numeric, errors="raise")
    if dias[medidas].isna().any().any() or dias[medidas].isin([float("inf"), -float("inf")]).any().any():
        raise ValueError("Há medições ausentes ou infinitas.")
    if dias["precipitacao_mm"].lt(0).any() or dias["temp_max_c"].lt(dias["temp_min_c"]).any():
        raise ValueError("Foram encontradas medições inconsistentes.")
    return dias


def agregar(dias):
    base = dias.assign(
        ano=dias["data"].dt.year,
        mes=dias["data"].dt.month,
        dia_chuvoso=dias["precipitacao_mm"].ge(1),
    )
    mensal = base.groupby(["ano", "mes"], as_index=False).agg(
        precipitacao_mm=("precipitacao_mm", "sum"),
        dias_chuvosos=("dia_chuvoso", "sum"),
        temp_max_media_c=("temp_max_c", "mean"),
        temp_min_media_c=("temp_min_c", "mean"),
        dias=("data", "size"),
    )
    return mensal


def graficos(mensal):
    mensalidade = mensal.groupby("mes").agg(
        precipitacao_mm=("precipitacao_mm", "mean"),
        temp_max_media_c=("temp_max_media_c", "mean"),
        temp_min_media_c=("temp_min_media_c", "mean"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained")
    fig.patch.set_facecolor("#f5f8fb")
    fig.suptitle("Clima em Aracaju | 2020–2025", fontsize=20, color="#102a43", fontweight="bold")
    x = range(1, 13)
    chuva, temp = axes
    chuva.bar(x, mensalidade["precipitacao_mm"], color="#176b87", width=0.7)
    chuva.set_title("Precipitação mensal média", loc="left", fontweight="bold")
    chuva.set_ylabel("Precipitação (mm)")
    temp.plot(x, mensalidade["temp_max_media_c"], color="#b94532", marker="o", label="Máximas")
    temp.plot(x, mensalidade["temp_min_media_c"], color="#216886", marker="o", label="Mínimas")
    temp.set_title("Temperaturas médias por mês", loc="left", fontweight="bold")
    temp.set_ylabel("Temperatura (°C)")
    temp.legend(frameon=False, loc="best")
    for ax in axes:
        ax.set_xticks(x, MONTHS, fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.25)
    fig.savefig(ROOT / "imagens" / "sazonalidade.png", dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atualizar", action="store_true", help="Baixa novamente o mesmo recorte da API.")
    args = parser.parse_args()
    snapshot = ROOT / "dados" / "origem.json"
    if args.atualizar:
        with urlopen(SOURCE, timeout=30) as resposta:
            texto = resposta.read().decode("utf-8")
        dias = carregar(json.loads(texto))
        snapshot.write_text(texto, encoding="utf-8")
    else:
        dias = carregar(json.loads(snapshot.read_text(encoding="utf-8-sig")))
    mensal = agregar(dias)
    if len(mensal) != 72 or mensal["dias"].sum() != len(dias):
        raise ValueError("A agregação não preservou todos os dias.")
    for linha in mensal.itertuples(index=False):
        if linha.dias != calendar.monthrange(linha.ano, linha.mes)[1]:
            raise ValueError("Mês incompleto após agregação.")
    dias.to_csv(ROOT / "dados" / "diario.csv", index=False)
    mensal.to_csv(ROOT / "dados" / "mensal.csv", index=False, float_format="%.4f")
    (ROOT / "imagens").mkdir(exist_ok=True)
    graficos(mensal)
    perfil = mensal.groupby("mes")["precipitacao_mm"].mean()
    print(f"{len(dias)} dias válidos e {len(mensal)} meses completos.")
    print(f"Mês mais chuvoso na média: {MONTHS[perfil.idxmax()-1]} ({perfil.max():.1f} mm).")
    print(f"Mês menos chuvoso na média: {MONTHS[perfil.idxmin()-1]} ({perfil.min():.1f} mm).")
    print(mensal.groupby("ano")["precipitacao_mm"].sum().round(1).to_string())


if __name__ == "__main__":
    main()
