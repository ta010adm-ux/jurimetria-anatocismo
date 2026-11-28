# Jurimetria — capitalização de juros (anatocismo) no TJSP e no TJCE

Estudo reproduzível sobre como o TJSP e o TJCE julgam a **capitalização de juros** em contratos. A base tem **46.564 decisões** de segunda instância. Partimos dos dados abertos da Associação Brasileira de Jurimetria (ABJ) e acrescentamos três etapas: classificação automática, **validação com leitura humana** e um **modelo preditivo** com separação entre treino e teste.

> **Resultado principal.** Em cerca de **92%** das decisões que tomam posição, o tribunal admite a capitalização ou não reconhece a ilegalidade. Em cerca de **3,4%**, ele a afasta ou limita. Esses números já estão corrigidos pelo erro medido na amostra de teste. A câmara julgadora é a variável que mais explica a decisão: mesmo comparando só casos bancários e contando cada texto repetido uma vez, as taxas vão de 55% a 97%.

## Como rodar

```bash
pip install -r requirements.txt
cd scripts
python3 0_baixar_dados.py        # baixa as planilhas da ABJ (sem login)
python3 1_limpar.py              # qualidade, deduplicação, anonimização
python3 2_classificar.py         # regras: resultado do recurso e posição sobre a tese
python3 3_amostra_validacao.py desenvolvimento   # amostra para ajustar as regras
python3 4_validar.py desenvolvimento
python3 3_amostra_validacao.py teste             # amostra nova, sorteada com as regras já congeladas
python3 4_validar.py teste
python3 5_analisar.py            # taxas corrigidas, IC 95%, câmaras, gráficos
python3 6_modelo.py              # modelo preditivo com treino e teste
```

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `scripts/` | Etapas numeradas de 0 a 6, mais `config.py` e `regras.py`, que guarda as regras de classificação congeladas |
| `dados/brutos/` | Planilhas da ABJ (não versionadas; o script 0 baixa de novo) |
| `dados/processados/` | `decisoes_classificadas_sem_texto.csv`, com rótulos e metadados e **sem o texto das ementas** |
| `validacao/` | As amostras lidas por humano: desenvolvimento (60 + 42) e teste (45 + 35) |
| `resultados/tabelas/` | Métricas de validação, matrizes de confusão, taxas, câmaras, modelo |
| `resultados/figuras/` | Gráficos |

Leia também a [METODOLOGIA.md](METODOLOGIA.md) e o [RELATORIO.md](RELATORIO.md).

## Créditos

- **Dados:** [abjur/levantamentos](https://github.com/abjur/levantamentos), pasta `data-raw/anatocismo` (MIT, © 2021 abjur).
- **Organização em scripts numerados:** o estudo de dano moral da ABJ.
- **Classificação por frases do dispositivo:** o estudo de justiça gratuita da ABJ.
- **Validação por amostra lida por humano:** o padrão do CyberJustice Lab.
- **Modelo preditivo com treino e teste e comparação com a linha de base:** Lage-Freitas et al., *Predicting Brazilian Court Decisions*, PeerJ Computer Science, 2022.
- **Cuidados éticos e de LGPD na pesquisa empírica:** Benatti.

Este estudo não é aconselhamento jurídico.
