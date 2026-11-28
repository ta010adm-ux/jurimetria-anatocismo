"""Caminhos e parâmetros comuns a todos os scripts."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "dados" / "brutos"
PROCESSADOS = RAIZ / "dados" / "processados"
VALIDACAO = RAIZ / "validacao"
FIGURAS = RAIZ / "resultados" / "figuras"
TABELAS = RAIZ / "resultados" / "tabelas"
for p in (BRUTOS, PROCESSADOS, VALIDACAO, FIGURAS, TABELAS):
    p.mkdir(parents=True, exist_ok=True)

FONTE_URL = "https://raw.githubusercontent.com/abjur/levantamentos/master/data-raw/anatocismo/{arquivo}"
ARQUIVOS = {"TJSP": "decisoes_tjsp.xlsx", "TJCE": "decisoes_tjce.xlsx"}
SEMENTE = 2026          # garante que as amostras sejam sempre as mesmas
N_MINIMO = 30           # abaixo disso, a taxa de uma câmara não é exibida como resultado
