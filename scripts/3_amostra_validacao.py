"""Etapa 3 — sorteia amostras de controle (padrão do CyberJustice-TJSP).

Duas amostras, como treino e teste num modelo preditivo:
- desenvolvimento (semente 2026): usada para ENCONTRAR e CORRIGIR erros das regras;
- teste (semente 2027): sorteada só DEPOIS de as regras estarem congeladas,
  e usada apenas para MEDIR. É o número que vale para o relatório.

A pessoa que revisa preenche `tese_revisada` / `resultado_revisado`
sem ver a classificação automática (a amostra é embaralhada).

Uso: python 3_amostra_validacao.py desenvolvimento|teste
"""
import sys
import pandas as pd
from config import PROCESSADOS, VALIDACAO

etapa = sys.argv[1] if len(sys.argv) > 1 else "teste"
semente = {"desenvolvimento": 2026, "teste": 2027}[etapa]
n_tese, n_res = {"desenvolvimento": (15, 6), "teste": (15, 5)}[etapa]

df = pd.read_parquet(PROCESSADOS / "decisoes_classificadas.parquet")
if etapa == "teste":  # nao reaproveita decisoes ja lidas no desenvolvimento
    ja_lidas = set()
    for f in VALIDACAO.glob("desenvolvimento_*.csv"):
        ja_lidas |= set(pd.read_csv(f)["id_decisao"])
    df = df[~df["id_decisao"].isin(ja_lidas)]

tese = (df[df["tese"] != "nao_menciona"].groupby("tese", group_keys=False)
        .apply(lambda g: g.sample(min(n_tese, len(g)), random_state=semente)))
resultado = (df.groupby("resultado", group_keys=False)
             .apply(lambda g: g.sample(min(n_res, len(g)), random_state=semente)))

for nome, amostra, col in [("tese", tese, "tese_revisada"), ("resultado", resultado, "resultado_revisado")]:
    out = amostra[["id_decisao", "tribunal", "n_processo", "ementa"]].sample(frac=1, random_state=semente)
    out[col] = ""
    out["observacao"] = ""
    out.to_csv(VALIDACAO / f"{etapa}_{nome}.csv", index=False)
    print(f"{etapa}_{nome}.csv: {len(out)} decisões")
