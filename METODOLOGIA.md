# Metodologia

Seguimos o mesmo roteiro das pesquisas abertas que estudamos (ABJ, CyberJustice, Lage-Freitas):

**pergunta e recorte → coleta → organização em scripts numerados → classificação → validação → análise → publicação**

## 1. Pergunta e recorte

**Pergunta.** Quando uma decisão de segunda instância trata de capitalização de juros, o tribunal admite a prática ou a afasta? Essa posição varia por tribunal, por ano e por câmara?

| Item | Recorte |
|---|---|
| Tribunais | TJSP e TJCE |
| Instância | 2º grau (apelações, agravos, embargos) |
| Período | publicações de 2014 a 2021 (a base da ABJ) |
| Seleção | a ABJ buscou "capitalização" e "anatocismo" nas ementas |
| Unidade | a decisão (ementa) |

Pela Tabela Processual Unificada do CNJ, os assuntos mais frequentes na base são Contratos Bancários (código 9607) e Promessa de Compra e Venda (código 10577). Confira os códigos na TPU antes de replicar o recorte em outra base.

## 2. Coleta

`0_baixar_dados.py` baixa as duas planilhas públicas da ABJ. Não há login, senha nem captcha.

**Cuidados herdados dos estudos analisados:**
- um script da ABJ traz login e senha escritos no próprio código; não reutilizamos nenhuma credencial;
- não usamos a quebra de captcha do TJMG presente no `juscraper`;
- não usamos o estudo "fabio-consumidor", porque os dados dele são simulados com `sample()`.

## 3. Organização e limpeza (`1_limpar.py`)

- **Datas.** O campo `data_julgamento` do TJSP é inconsistente: há 16 julgamentos datados antes do ano do próprio processo e 232 publicações anteriores ao julgamento. Por isso usamos o ano de **publicação**.
- **Duplicatas.** Removemos 148 linhas que repetiam o mesmo processo com a mesma ementa, além de 19 ementas vazias.
- **Identificador.** A coluna `id` da ABJ não é única no TJSP, então criamos `id_decisao`.
- **LGPD.** Mascaramos números de CPF e CNPJ. A base publicada **não contém o texto das ementas**, só rótulos e metadados públicos (processo, câmara, relator, ano).

## 4. Classificação (`2_classificar.py`, `regras.py`)

São regras de texto explícitas, sem inteligência artificial, para qualquer pessoa poder auditar.

**Resultado do recurso.** Lemos as frases do dispositivo ("negaram provimento", "deram parcial provimento" etc.). As categorias são: provido, parcial, não provido, não conhecido, anulada, misto (recursos de partes diferentes com resultados opostos) e indeterminado.

**Posição sobre a capitalização.** A ementa é dividida em trechos (separados por travessão, ponto e vírgula, dois-pontos ou ponto final) e só os trechos sobre capitalização são analisados. Cada sinal de licitude soma +1 e cada sinal de ilicitude soma −1. Uma negação próxima inverte o sinal ("não há capitalização ilegal" conta como licitude). Expressões fortes, como "afastada a capitalização mensal" ou "somente anual", decidem direto.

| Rótulo | Definição |
|---|---|
| `licita` | o tribunal não reconheceu capitalização ilegal (admitiu a prática ou disse que ela não existe) |
| `ilicita` | o tribunal afastou ou limitou a capitalização |
| `sem_posicao` | o tema aparece, mas não há decisão sobre ele (perícia, anulação, não conhecimento) |
| `nao_menciona` | o tema não aparece na ementa |

## 5. Validação: desenvolvimento e teste

Usamos a mesma lógica de treino e teste dos modelos preditivos.

1. **Desenvolvimento** (semente 2026): uma amostra estratificada por rótulo (60 decisões para tese, 42 para resultado) foi lida **às cegas**, sem ver o rótulo automático. As regras foram ajustadas com base nos erros encontrados.
2. **Congelamento:** depois disso, `regras.py` não muda mais.
3. **Teste** (semente 2027): uma amostra **nova** (45 + 35), sem nenhuma decisão já lida, rotulada às cegas. **Só esta amostra mede o desempenho real.**

As métricas são precisão e sensibilidade por categoria, com intervalo de confiança de 95% pelo método de Wilson, que funciona bem com amostras pequenas.

**Limitação da validação.** A leitura foi feita por um único revisor (Claude). Para um estudo publicável, convém uma segunda leitura humana e o cálculo da concordância entre revisores (kappa de Cohen).

## 6. Análise (`5_analisar.py`)

- **Correção pelo erro.** A regra erra de forma desigual: acerta 100% quando diz "lícita", mas só cerca de um terço das vezes quando diz "ilícita". Por isso estimamos a distribuição real com a matriz de confusão do teste: real = Σ (contagem automática × P(real | automático)).
- **Mínimo de casos.** Câmaras com menos de 30 decisões **distintas** ficam fora do ranking. Julgamentos em lote com a mesma ementa contam uma vez (os primeiros 200 caracteres, sem acentos e em minúsculas, servem de assinatura do texto).
- **Confusão.** Câmaras de direito imobiliário julgam sobretudo promessas de compra e venda, que têm outra lógica. Elas entrariam no ranking como se fossem "mais rigorosas" sem ser. Por isso a comparação entre câmaras usa **só assuntos bancários**.

## 7. Modelo preditivo (`6_modelo.py`)

- **Pergunta:** só com os dados de capa (câmara, ano, classe, assunto e tribunal), dá para prever se a decisão admite a capitalização?
- **Entradas:** o texto da ementa não entra no modelo, porque o rótulo foi tirado dele. Usá-lo seria vazamento de informação.
- **Método:** regressão logística com pesos balanceados; 75% dos dados para treino e 25% para teste; validação cruzada em 5 partes, só no treino.
- **Comparação com a linha de base:** o modelo é comparado com a regra "chutar sempre a classe mais comum".
- **Importância das variáveis:** medida pela queda de AUC quando cada variável é embaralhada (importância por permutação).

## 8. Publicação

Publicamos o código, as amostras de validação e a base sem texto, sob licença MIT. Não publicamos credenciais nem dados pessoais. Os perfis por câmara são estatísticas descritivas de decisões públicas. Não servem para decisão automatizada sobre pessoas: a LGPD, no art. 20, garante revisão das decisões tomadas só por tratamento automatizado.
