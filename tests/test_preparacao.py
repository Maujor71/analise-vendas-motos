import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from preparacao import bootstrap_mediana, extrair_fabricante, preparar  # noqa: E402


def test_extrair_fabricante_maior_prefixo():
    fabricantes = ["Hero", "Hero Honda", "Royal Enfield"]
    assert extrair_fabricante("Hero Honda CD100SS", fabricantes) == "Hero Honda"
    assert extrair_fabricante("Royal Enfield Classic 350", fabricantes) == "Royal Enfield"
    assert extrair_fabricante("Marca Desconhecida X", fabricantes) is None


def test_preparar_idade_e_razao_preco():
    bikes = pd.DataFrame({"name": ["Honda Dio"], "selling_price": [45000], "year": [2017],
                          "seller_type": ["Individual"], "owner": ["1st owner"],
                          "km_driven": [5650], "ex_showroom_price": [60000.0]})
    companies = pd.DataFrame({"company_name": ["Honda"]})
    df = preparar(bikes, companies)
    assert df.loc[0, "company"] == "Honda"
    assert df.loc[0, "age"] == 3
    assert df.loc[0, "price_ratio"] == 0.75


def test_bootstrap_mediana_intervalo_contem_mediana():
    med, lo, hi = bootstrap_mediana([10, 20, 30, 40, 50], n=500)
    assert lo <= med <= hi
