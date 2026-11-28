"""Etapa 5 — análise com correção pelo erro medido na amostra de teste.

Por que corrigir? A amostra de teste mostrou que a regra acerta 100% quando diz
"licita", mas só ~1/3 das vezes quando diz "ilicita". Contar rótulos brutos
superestimaria a ilicitude. Usamos a matriz de confusão do TESTE para estimar
a distribuição real: real_c = soma_k n_auto_k × P(real=c | auto=k).

Cuidados (aula de modelos preditivos / sinal e ruído):
- taxas acompanhadas de intervalo de confiança de 95% (Wilson);
- câmaras com menos de N_MINIMO decisões DISTINTAS (textos repetidos contam uma vez)
  não entram no ranking.
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from config import FIGURAS, N_MINIMO, PROCESSADOS, TABELAS, VALIDACAO


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0, c - m), min(1, c + m))


df = pd.read_parquet(PROCESSADOS / "decisoes_classificadas.parquet")
tese = df[df["tese"] != "nao_menciona"].copy()

# P(real | automatico) estimada na amostra de TESTE
t = pd.read_csv(VALIDACAO / "teste_tese.csv").merge(df[["id_decisao", "tese"]], on="id_decisao")
P = pd.crosstab(t["tese"], t["tese_revisada"], normalize="index")
P.to_csv(TABELAS / "probabilidade_real_dado_automatico.csv")


def corrigida(sub):
    cont = sub["tese"].value_counts()
    est = sum(cont.get(k, 0) * P.loc[k] for k in P.index)
    return est / est.sum()


linhas = []
for nome, sub in [("TOTAL", tese)] + [(tr, g) for tr, g in tese.groupby("tribunal")]:
    bruta = sub["tese"].value_counts(normalize=True)
    corr = corrigida(sub)
    linhas.append({"recorte": nome, "n": len(sub),
                   "licita_bruta": bruta.get("licita", 0), "licita_corrigida": corr.get("licita", 0),
                   "ilicita_bruta": bruta.get("ilicita", 0), "ilicita_corrigida": corr.get("ilicita", 0),
                   "sem_posicao_corrigida": corr.get("sem_posicao", 0)})
geral = pd.DataFrame(linhas)
geral.to_csv(TABELAS / "tese_geral_corrigida.csv", index=False)
print(geral.round(3).to_string(index=False))

# evolucao anual (TJSP)
anos = []
for ano, g in tese[tese["tribunal"] == "TJSP"].groupby("ano"):
    c = corrigida(g)
    anos.append({"ano": int(ano), "n": len(g), "ilicita_corrigida": c.get("ilicita", 0), "licita_corrigida": c.get("licita", 0)})
anos = pd.DataFrame(anos)
anos.to_csv(TABELAS / "tese_por_ano_tjsp.csv", index=False)

# ranking de camaras (TJSP): proporcao com rotulo "licita" (o rotulo mais confiavel, precisao 100% no teste)
# Cuidado com confusao (variavel escondida): camaras de competencia imobiliaria julgam
# promessas de compra e venda, em que a capitalizacao e tratada de outro modo. Comparar
# camaras so faz sentido dentro do MESMO tipo de caso: restringimos a assuntos bancarios.
BANCARIOS = r"Banc|C[ée]dula|Cart[ãa]o|Aliena[çc][ãa]o Fiduci|Arrendamento|Financiamento|M[úu]tuo|Abertura de Cr"
mix = tese[tese["tribunal"] == "TJSP"].groupby("orgao_julgador")["assunto"].agg(lambda s: s.str.contains(BANCARIOS, regex=True).mean())
mix.rename("proporcao_bancarios").to_csv(TABELAS / "camaras_tjsp_proporcao_bancarios.csv")
tese_banc = tese[(tese["tribunal"] == "TJSP") & tese["assunto"].str.contains(BANCARIOS, regex=True, na=False)]
# n efetivo: julgamentos em lote (mesma ementa) contam uma vez por camara
n_bruto = tese_banc.groupby("orgao_julgador").size().rename("n_bruto")
tese_banc = tese_banc.assign(assin=tese_banc["ementa"].str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
                             .str.lower().str.replace(r"\s+", " ", regex=True).str[:200]).drop_duplicates(["orgao_julgador", "assin"])
cam = tese_banc.groupby("orgao_julgador").agg(
    n=("tese", "size"), licita=("tese", lambda s: (s == "licita").sum())).reset_index()
cam = cam.join(n_bruto, on="orgao_julgador")
cam["repetidos_pct"] = 1 - cam["n"] / cam["n_bruto"]
cam = cam[cam["n"] >= N_MINIMO].copy()
cam["taxa_licita"] = cam["licita"] / cam["n"]
cam[["ic95_inf", "ic95_sup"]] = cam.apply(lambda r: pd.Series(wilson(r["licita"], r["n"])), axis=1)
cam = cam.sort_values("taxa_licita")
cam.to_csv(TABELAS / "camaras_tjsp_taxa_licita.csv", index=False)
print(f"\nCâmaras do TJSP com pelo menos {N_MINIMO} decisões distintas em assuntos bancários: {len(cam)} (repetidos removidos: {1 - len(tese_banc) / n_bruto.sum():.0%})")
print(cam.head(5).round(3).to_string(index=False)); print(cam.tail(5).round(3).to_string(index=False))

# resultado dos recursos (apelacoes)
res = df[df["classe"].str.contains("Apela", na=False)]["resultado"].value_counts()
res.to_csv(TABELAS / "resultado_apelacoes.csv")

# ---------------- graficos
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(anos["ano"], anos["licita_corrigida"] * 100, marker="o", color="#1f6f8b", label="Capitalização admitida ou inexistente")
ax.plot(anos["ano"], anos["ilicita_corrigida"] * 100, marker="o", color="#c0392b", label="Capitalização afastada ou limitada")
ax.set_ylabel("% das decisões (estimativa corrigida)")
ax.set_ylim(0, 100); ax.legend(frameon=False, loc="center right"); ax.set_title("TJSP: posição sobre a capitalização de juros, por ano de publicação")
fig.tight_layout(); fig.savefig(FIGURAS / "tese_por_ano_tjsp.png", dpi=160)

top = pd.concat([cam.head(8), cam.tail(8)])
fig, ax = plt.subplots(figsize=(7, 5.2))
y = range(len(top))
ax.errorbar(top["taxa_licita"] * 100, y, xerr=[(top["taxa_licita"] - top["ic95_inf"]) * 100, (top["ic95_sup"] - top["taxa_licita"]) * 100],
            fmt="o", color="#1f6f8b", ecolor="#9bb7c4", capsize=2)
ax.set_yticks(list(y)); ax.set_yticklabels(top["orgao_julgador"].str.replace("Câmara de Direito Privado", "Câm. Dir. Privado"), fontsize=8)
ax.set_xlabel("% de decisões que admitem a capitalização (IC 95%)")
ax.set_title(f"TJSP, só assuntos bancários: 8 câmaras com menor e maior taxa\n(mínimo de {N_MINIMO} decisões distintas)")
fig.tight_layout(); fig.savefig(FIGURAS / "camaras_tjsp.png", dpi=160)
print("\nFiguras salvas.")
