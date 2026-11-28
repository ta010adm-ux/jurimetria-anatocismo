"""Etapa 4 — compara a classificação automática com a leitura humana.

Calcula, para cada categoria: precisão (quando a regra diz X, quantas vezes
é X de fato), sensibilidade (dos casos X, quantos a regra achou) e o
intervalo de confiança de 95% (método de Wilson), porque a amostra é pequena.
"""
import math
import sys
import pandas as pd
from config import PROCESSADOS, TABELAS, VALIDACAO


def wilson(acertos, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = acertos / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margem = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0, centro - margem), min(1, centro + margem))


ETAPA = sys.argv[1] if len(sys.argv) > 1 else "teste"
df = pd.read_parquet(PROCESSADOS / "decisoes_classificadas.parquet")[["id_decisao", "tese", "resultado"]]
linhas = []
for nome, col, rev in [("tese", "tese", "tese_revisada"), ("resultado", "resultado", "resultado_revisado")]:
    a = pd.read_csv(VALIDACAO / f"{ETAPA}_{nome}.csv").merge(df, on="id_decisao")
    real = a[rev]
    auto = a[col]
    total_ok = int((real == auto).sum())
    lo, hi = wilson(total_ok, len(a))
    linhas.append({"classificacao": nome, "categoria": "GERAL", "n_auto": len(a), "acertos": total_ok,
                   "precisao": total_ok / len(a), "ic95_inf": lo, "ic95_sup": hi, "sensibilidade": None})
    for cat in sorted(set(auto) | set(real)):
        n_auto = int((auto == cat).sum())
        ok = int(((auto == cat) & (real == cat)).sum())
        n_real = int((real == cat).sum())
        lo, hi = wilson(ok, n_auto)
        linhas.append({"classificacao": nome, "categoria": cat, "n_auto": n_auto, "acertos": ok,
                       "precisao": ok / n_auto if n_auto else None, "ic95_inf": lo, "ic95_sup": hi,
                       "sensibilidade": ok / n_real if n_real else None})
    pd.crosstab(auto.rename("automatica"), real.rename("revisada")).to_csv(TABELAS / f"matriz_confusao_{ETAPA}_{nome}.csv")
    print(f"\nMatriz de confusão — {nome}\n", pd.crosstab(auto.rename("automatica"), real.rename("revisada")))

res = pd.DataFrame(linhas)
res.to_csv(TABELAS / f"validacao_{ETAPA}.csv", index=False)
print("\n", res.round(2).to_string(index=False))
