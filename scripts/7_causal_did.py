"""Etapa 7 — inferência causal por diferença em diferenças (DiD).

Pergunta: as Súmulas 539 e 541 do STJ (publicadas em 15/06/2015) aumentaram a
proporção de decisões do TJSP que admitem a capitalização nos casos BANCÁRIOS?
Tratados: assuntos bancários (a súmula vale para o SFN).
Controle: demais assuntos (imobiliários, títulos de crédito etc.), fora do SFN.
Pré: jan–mai/2015. Pós: jul/2015–jun/2016 (junho de 2015, mês da transição, excluído).
Premissa: sem a súmula, os dois grupos teriam evoluído em paralelo (checada no pré).
Expectativa teórica: efeito perto de zero, porque o STJ já havia firmado a tese
no REsp 973.827 (repetitivo, 2012); as súmulas só consolidaram.
"""
import pandas as pd, statsmodels.formula.api as smf
from config import PROCESSADOS, TABELAS
df = pd.read_parquet(PROCESSADOS / "decisoes_classificadas.parquet")
df["data"] = pd.to_datetime(df["data_publicacao"], errors="coerce")
t = df[(df.tribunal == "TJSP") & df.tese.isin(["licita", "ilicita"])].copy()
B = r"Banc|C[ée]dula|Cart[ãa]o|Aliena[çc][ãa]o Fiduci|Arrendamento|Financiamento|M[úu]tuo|Abertura de Cr"
t["tratado"] = t.assunto.str.contains(B, na=False).astype(int)
t["y"] = (t.tese == "licita").astype(int)
t = t[(t.data >= "2015-01-01") & (t.data < "2016-07-01") & (t.data.dt.to_period("M") != pd.Period("2015-06"))]
t["pos"] = (t.data >= "2015-07-01").astype(int)
t["mes"] = t.data.dt.to_period("M").astype(str)

m = smf.ols("y ~ tratado * pos", data=t).fit(cov_type="cluster", cov_kwds={"groups": t["orgao_julgador"]})
ef, ic = m.params["tratado:pos"], m.conf_int().loc["tratado:pos"]
print(t.groupby(["tratado", "pos"]).y.agg(["mean", "size"]).round(3))
print(f"\nEfeito DiD: {ef:+.3f} (IC 95% {ic[0]:+.3f} a {ic[1]:+.3f}); p = {m.pvalues['tratado:pos']:.3f}")

# checagem de tendências paralelas no pré: diferença tratado-controle mês a mês
pre = t[t.pos == 0].groupby(["mes", "tratado"]).y.mean().unstack()
pre["diferenca"] = pre[1] - pre[0]
tend = smf.ols("y ~ tratado * mesn", data=t[t.pos == 0].assign(mesn=t.data.dt.month)).fit(
    cov_type="cluster", cov_kwds={"groups": t[t.pos == 0]["orgao_julgador"]})
print("\nPré-período (diferença mensal tratado − controle):\n", pre.round(3))
print(f"Tendência diferencial no pré: {tend.params['tratado:mesn']:+.4f}/mês, p = {tend.pvalues['tratado:mesn']:.3f}")
pd.DataFrame({"efeito": [ef], "ic_inf": [ic[0]], "ic_sup": [ic[1]], "p": [m.pvalues["tratado:pos"]],
              "tendencia_pre": [tend.params["tratado:mesn"]], "p_tendencia": [tend.pvalues["tratado:mesn"]],
              "n": [len(t)]}).to_csv(TABELAS / "causal_did_sumulas_539_541.csv", index=False)
