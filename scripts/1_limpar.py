"""Etapa 1 — limpeza e controle de qualidade.

Cuidados aplicados (ver METODOLOGIA.md):
1. Remove duplicidades (mesmo processo, mesma ementa).
2. Usa a data de PUBLICAÇÃO como referência temporal: na base do TJSP, a coluna
   de data de julgamento tem incoerências (julgamentos anteriores ao ano do
   próprio processo e 232 publicações anteriores ao julgamento).
3. Anonimiza CPF e CNPJ que apareçam no texto das ementas.
4. Gera um relatório de qualidade em resultados/tabelas/qualidade_dados.csv.
"""
import pandas as pd
from config import ARQUIVOS, BRUTOS, PROCESSADOS, TABELAS
from regras import anonimizar

bases, qualidade = [], []
for tribunal, arquivo in ARQUIVOS.items():
    df = pd.read_excel(BRUTOS / arquivo)
    n0 = len(df)
    df["tribunal"] = tribunal
    ano_cnj = df["n_processo"].str.extract(r"\d{7}-\d{2}\.(\d{4})")[0].astype(float)
    julg = pd.to_datetime(df["data_julgamento"], dayfirst=True, errors="coerce")
    publ = pd.to_datetime(df["data_publicacao"], dayfirst=True, errors="coerce")
    q = {
        "tribunal": tribunal,
        "linhas_originais": n0,
        "ementas_vazias": int(df["ementa"].isna().sum()),
        "julgamento_antes_do_ano_do_processo": int((julg.dt.year < ano_cnj).sum()),
        "publicacao_antes_do_julgamento": int((publ < julg).sum()),
        "publicacao_antes_do_ano_do_processo": int((publ.dt.year < ano_cnj).sum()),
    }
    df["data_publicacao"] = publ
    df["ano"] = publ.dt.year
    df["ano_processo"] = ano_cnj
    df = df.dropna(subset=["ementa"])
    df = df.drop_duplicates(subset=["n_processo", "ementa"])
    df["ementa"] = df["ementa"].map(anonimizar)
    q["duplicadas_removidas"] = n0 - q["ementas_vazias"] - len(df)
    q["linhas_finais"] = len(df)
    qualidade.append(q)
    bases.append(df)

base = pd.concat(bases, ignore_index=True)
base["id_decisao"] = range(1, len(base) + 1)
cols = ["id_decisao", "tribunal", "n_processo", "classe", "assunto", "comarca",
        "orgao_julgador", "relatora", "data_publicacao", "ano", "ano_processo", "ementa"]
base[cols].to_parquet(PROCESSADOS / "decisoes_limpas.parquet", index=False)
pd.DataFrame(qualidade).to_csv(TABELAS / "qualidade_dados.csv", index=False)
print(pd.DataFrame(qualidade).to_string(index=False))
