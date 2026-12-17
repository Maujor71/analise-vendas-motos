"""Um comando reproduz tabelas, figuras e o resumo da análise.

Uso:  python scripts/reproduzir_analise.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from preparacao import bootstrap_mediana, bootstrap_spearman, preparar  # noqa: E402


def main():
    bikes = pd.read_csv(ROOT / "data/raw/bike.csv")
    companies = pd.read_csv(ROOT / "data/raw/companies.csv")
    df = preparar(bikes, companies)
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    df.to_csv(ROOT / "data/processed/bikes_preparadas.csv", index=False)

    resumo = {
        "n_anuncios": int(len(df)),
        "duplicados_exatos": int(df.duplicated(subset=list(bikes.columns)).sum()),
        "ano_min": int(df["year"].min()), "ano_max": int(df["year"].max()),
        "fabricante_identificado_pct": round(float(df["company"].notna().mean() * 100), 1),
        "ex_showroom_ausente_pct": round(float(df["ex_showroom_price"].isna().mean() * 100), 1),
    }
    for nome, coluna in [("preco_venda", "selling_price"), ("km", "km_driven"), ("idade", "age")]:
        med, lo, hi = bootstrap_mediana(df[coluna])
        resumo[nome] = {"mediana": med, "ic95": [lo, hi]}
    for nome, x, y in [("idade_x_preco", "age", "selling_price"),
                       ("km_x_preco", "km_driven", "selling_price"),
                       ("km_ano_x_preco", "km_per_year", "selling_price")]:
        rho, lo, hi, n = bootstrap_spearman(df[x], df[y])
        resumo[nome] = {"spearman": rho, "ic95": [lo, hi], "n": n}

    por_fabricante = (df.groupby("company")
                      .agg(anuncios=("selling_price", "size"),
                           preco_mediano=("selling_price", "median"),
                           preco_medio=("selling_price", "mean"),
                           km_mediano=("km_driven", "median"),
                           ano_mediano=("year", "median"))
                      .sort_values("anuncios", ascending=False))
    por_fabricante.to_csv(reports / "por_fabricante.csv")

    por_dono = (df.groupby("owner")
                .agg(anuncios=("selling_price", "size"),
                     preco_mediano=("selling_price", "median"),
                     km_mediano=("km_driven", "median"),
                     idade_mediana=("age", "median")))
    por_dono.to_csv(reports / "por_numero_donos.csv")

    faixas_km = pd.cut(df["km_driven"], [0, 10000, 25000, 50000, 100000, np.inf],
                       labels=["até 10 mil", "10–25 mil", "25–50 mil", "50–100 mil", "acima de 100 mil"])
    por_km = df.groupby(faixas_km, observed=True).agg(
        anuncios=("selling_price", "size"), preco_mediano=("selling_price", "median"))
    por_km.to_csv(reports / "por_faixa_km.csv")

    # Critério de compra da análise original, com idade em relação a 2020.
    candidatas = df[(df["age"] <= 3) & (df["km_driven"] <= 40000)
                    & (df["owner"] == "1st owner") & (df["seller_type"] == "Individual")
                    & (df["selling_price"] < df["ex_showroom_price"])].copy()
    candidatas["desconto_pct"] = (1 - candidatas["price_ratio"]) * 100
    candidatas = candidatas.sort_values("desconto_pct", ascending=False)
    candidatas.to_csv(reports / "candidatas_compra.csv", index=False)
    resumo["candidatas_criterio_original"] = int(len(candidatas))

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    axes[0].hist(df["selling_price"] / 1000, bins=40, color="#2c7fb8")
    axes[0].set_xlabel("Preço de venda (mil rúpias)"); axes[0].set_ylabel("Anúncios")
    axes[0].set_title("Preço é fortemente assimétrico")
    axes[1].scatter(df["age"], df["selling_price"] / 1000, s=8, alpha=0.45, color="#2c7fb8")
    axes[1].set_xlabel("Idade em 2020 (anos)"); axes[1].set_ylabel("Preço (mil rúpias)")
    axes[1].set_title("Idade × preço")
    top = por_fabricante.head(10).iloc[::-1]
    axes[2].barh(top.index, top["anuncios"], color="#2c7fb8")
    axes[2].set_xlabel("Anúncios"); axes[2].set_title("Fabricantes mais frequentes")
    fig.tight_layout(); fig.savefig(reports / "figura_resumo.png", dpi=150); plt.close(fig)

    (reports / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    print(f"\nTabelas e figura em {reports}")


if __name__ == "__main__":
    main()
