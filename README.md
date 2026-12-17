# Quais motos usadas vale comprar para revender?
[![CI](https://github.com/Maujor71/analise-vendas-motos/actions/workflows/ci.yml/badge.svg)](https://github.com/Maujor71/analise-vendas-motos/actions/workflows/ci.yml)
Análise de **1.061 anúncios de motocicletas usadas** para apoiar uma decisão de compra para revenda: o que se associa ao preço pedido, quais fabricantes concentram a oferta e quais motos passam numa triagem de compra. Reconstrução do trabalho original do repositório `projeto_curso_git`, com medianas, intervalos por bootstrap e tamanho de grupo explícito.

![Resumo da análise](reports/figura_resumo.png)

## Achados principais

- **Retrato:** anos de 1988 a 2020, preço mediano de **45.000 rúpias** (IC95 40.000–45.000), quilometragem mediana de 25.000 km e idade mediana de 5 anos em 2020. O preço é fortemente assimétrico (máximo de 760.000), por isso a mediana — não a média — é a medida central.
- **Idade e quilometragem** têm associação negativa forte com o preço (Spearman −0,70, IC95 −0,74 a −0,66; e −0,56, IC95 −0,60 a −0,51). Quilometragem por ano não se associa (−0,02 de distância do zero no intervalo). Correlação não é causa: modelo e fabricante confundem essas leituras.
- **Fabricantes:** Bajaj (260 anúncios), Honda (204) e Hero (144) concentram a oferta; Royal Enfield (109) e KTM (24) têm preços medianos bem maiores (123.000 e 142.500 rúpias). Tabelas completas em `reports/`.
- **Número de donos:** motos de 1º dono (924 anúncios) têm preço mediano de 45.000 rúpias contra 32.000 das de 2º dono (123). Grupos de 3º (11) e 4º dono (3) são pequenos demais para concluir — a análise original, pela média, chamou as de 4 donos de “mais caras” por causa de uma Harley-Davidson em 3 anúncios. Revendedores são só 6 anúncios: não dá para comparar com pessoa física.
- **Triagem de compra:** pelo critério original (até 3 anos, até 40 mil km, único dono, pessoa física e preço pedido abaixo do preço de tabela), **157 motos** passam, ordenadas por desconto em `reports/candidatas_compra.csv`. É triagem, não recomendação: sem custo de revisão, margem, liquidez por modelo e estado real, desconto não é lucro.

## Dados e origem

Dataset público do Kaggle, [Motorcycle Dataset](https://www.kaggle.com/datasets/nehalbirla/motorcycle-dataset), de Nehal Birla e colaborador, atualizado em 2020 e coletado por webscraping; licença declarada “Database: Open Database, Contents: Database Contents” (ODbL/DbCL) — ver `data/README.md`. Sem dado pessoal: os anúncios não trazem vendedor identificado. Definições: `selling_price` é preço pedido, não transacionado; idade é calculada em relação a 2020; fabricante é extraído do nome pelo maior prefixo da lista `companies.csv`; `ex_showroom_price` está ausente em 41,0% dos anúncios.

## Como reproduzir

```bash
pip install -r requirements.txt
python scripts/reproduzir_analise.py
```

Isso regenera `data/processed/bikes_preparadas.csv`, as tabelas e a figura em `reports/` e o `reports/resumo.json` com os números citados. Testes:

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

## Estrutura

```text
notebooks/01-analise-vendas-motos.ipynb   narrativa da análise
src/preparacao.py                         preparação, fabricante, bootstrap
scripts/reproduzir_analise.py             um comando regenera tudo
data/raw/                                 bike.csv e companies.csv (origem acima)
data/processed/                           base preparada gerada pelo script
reports/                                  tabelas, figura e resumo em JSON
tests/                                    testes da preparação
```

## Limites

Anúncios raspados de uma plataforma, sem amostragem conhecida — não representam o mercado inteiro nem o Brasil, e os preços são em rúpias de anúncios até 2020. Sem data do anúncio, região ou estado de conservação; 6 duplicados exatos e quilometragens extremas (até 880 mil km) sugerem erro de digitação. A lista de fabricantes inclui modelos como se fossem fabricantes (ex.: Activa), então a extração é aproximada. Nada aqui estima causalidade, preço de venda realizado ou retorno de revenda.

## Licença

Código e texto: MIT (ver `LICENSE`). Dado: ODbL/DbCL conforme a fonte, com atribuição em `data/README.md`.
