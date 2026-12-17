"""Preparação reproduzível da base de motocicletas usadas.

Referência temporal: o dataset foi atualizado no Kaggle em 2020 e o ano
mais recente dos anúncios é 2020; a idade é calculada em relação a 2020,
como na análise original, e declarada explicitamente.
"""
import numpy as np
import pandas as pd

ANO_REFERENCIA = 2020


def extrair_fabricante(nome, fabricantes):
    """Fabricante = maior prefixo conhecido do nome do anúncio."""
    nome = str(nome).strip()
    candidatos = [f for f in fabricantes if nome.lower().startswith(str(f).lower())]
    if not candidatos:
        return None
    return max(candidatos, key=len)


def preparar(bikes, companies):
    df = bikes.copy()
    fabricantes = companies["company_name"].dropna().astype(str).tolist()
    df["company"] = [extrair_fabricante(n, fabricantes) for n in df["name"]]
    df["age"] = ANO_REFERENCIA - df["year"]
    df["km_per_year"] = df["km_driven"] / df["age"].replace(0, np.nan)
    df["price_ratio"] = df["selling_price"] / df["ex_showroom_price"]
    return df


def bootstrap_mediana(valores, n=2000, seed=42):
    """Mediana e IC95 por bootstrap percentílico."""
    v = np.asarray(pd.Series(valores).dropna(), dtype=float)
    rng = np.random.default_rng(seed)
    amostras = rng.choice(v, size=(n, len(v)), replace=True)
    medianas = np.median(amostras, axis=1)
    return float(np.median(v)), float(np.percentile(medianas, 2.5)), float(np.percentile(medianas, 97.5))


def bootstrap_spearman(x, y, n=2000, seed=42):
    """Correlação de Spearman e IC95 por bootstrap de pares."""
    pares = pd.DataFrame({"x": x, "y": y}).dropna()
    rho = pares["x"].corr(pares["y"], method="spearman")
    rng = np.random.default_rng(seed)
    valores = []
    arr = pares.to_numpy()
    for _ in range(n):
        amostra = arr[rng.integers(0, len(arr), len(arr))]
        valores.append(pd.Series(amostra[:, 0]).corr(pd.Series(amostra[:, 1]), method="spearman"))
    return float(rho), float(np.nanpercentile(valores, 2.5)), float(np.nanpercentile(valores, 97.5)), len(pares)
