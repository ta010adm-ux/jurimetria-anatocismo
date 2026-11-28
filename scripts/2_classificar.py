"""Etapa 2 — classificação por frases (técnica do estudo justica-gratuita, ABJ).

Gera duas colunas: `resultado` (do recurso) e `tese` (sobre a capitalização).
A base publicada no repositório NÃO inclui o texto das ementas, só os rótulos
e metadados públicos; quem quiser o texto roda as etapas 0 a 2.
"""
import pandas as pd
from config import PROCESSADOS, TABELAS
from regras import classificar_resultado, classificar_tese

df = pd.read_parquet(PROCESSADOS / "decisoes_limpas.parquet")
df["resultado"] = df["ementa"].map(classificar_resultado)
df["tese"] = df["ementa"].map(classificar_tese)
df["financiamento_estudantil"] = df["ementa"].str.contains(
    r"estudantil|fies|ensino superior|credito educativo|financiamento educacional", case=False, regex=True)

df.to_parquet(PROCESSADOS / "decisoes_classificadas.parquet", index=False)
df.drop(columns=["ementa"]).to_csv(PROCESSADOS / "decisoes_classificadas_sem_texto.csv", index=False)

for col in ["resultado", "tese"]:
    t = pd.crosstab(df[col], df["tribunal"], margins=True)
    t.to_csv(TABELAS / f"distribuicao_{col}.csv")
    print(f"\n{col}\n", t)
print("\nMenções a financiamento estudantil:", int(df["financiamento_estudantil"].sum()))
