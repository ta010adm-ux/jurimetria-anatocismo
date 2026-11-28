"""Etapa 6 — modelo preditivo (padrão de "Predicting Brazilian Court Decisions",
Lage-Freitas et al., PeerJ 2022, e da aula de modelos preditivos do NDTJ).

Pergunta: só com dados de capa (câmara, ano, classe, assunto, tribunal), dá para
prever se a decisão vai ADMITIR a capitalização (rótulo "licita")?

Cuidados:
- separa treino (75%) e teste (25%) e usa validação cruzada só no treino;
- compara com a "linha de base" (chutar sempre a classe mais comum);
- NÃO usa o texto da ementa como entrada, porque o rótulo foi tirado dele.
"""
import json
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from config import PROCESSADOS, SEMENTE, TABELAS

df = pd.read_parquet(PROCESSADOS / "decisoes_classificadas.parquet")
df = df[df["tese"].isin(["licita", "ilicita"])].copy()
df["y"] = (df["tese"] == "licita").astype(int)
X = df[["orgao_julgador", "ano", "classe", "assunto", "tribunal"]].astype(str)
y = df["y"]

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=SEMENTE, stratify=y)
modelo = Pipeline([
    ("prep", ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), list(X.columns))])),
    ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
])
cv = cross_val_score(modelo, Xtr, ytr, cv=5, scoring="roc_auc")
modelo.fit(Xtr, ytr)
prob = modelo.predict_proba(Xte)[:, 1]
pred = (prob >= 0.5).astype(int)

base = max(yte.mean(), 1 - yte.mean())
metricas = {
    "n_treino": int(len(Xtr)), "n_teste": int(len(Xte)),
    "linha_de_base_acuracia": round(float(base), 3),
    "acuracia": round(float(accuracy_score(yte, pred)), 3),
    "precisao_licita": round(float(precision_score(yte, pred)), 3),
    "sensibilidade_licita": round(float(recall_score(yte, pred)), 3),
    "sensibilidade_ilicita": round(float(recall_score(1 - yte, 1 - pred)), 3),
    "auc_teste": round(float(roc_auc_score(yte, prob)), 3),
    "auc_validacao_cruzada_media": round(float(cv.mean()), 3),
}
imp = permutation_importance(modelo, Xte, yte, scoring="roc_auc", n_repeats=10, random_state=SEMENTE)
importancia = pd.Series(imp.importances_mean, index=X.columns).sort_values(ascending=False)
importancia.rename("queda_de_auc_ao_embaralhar").to_csv(TABELAS / "modelo_importancia_variaveis.csv")
json.dump(metricas, open(TABELAS / "modelo_metricas.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(metricas, indent=2, ensure_ascii=False))
print("\nImportância das variáveis (queda de AUC ao embaralhar):\n", importancia.round(4))
