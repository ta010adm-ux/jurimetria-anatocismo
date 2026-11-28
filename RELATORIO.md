# Relatório — capitalização de juros no TJSP e no TJCE

## 1. Base

| | TJSP | TJCE | Total |
|---|---:|---:|---:|
| Decisões depois da limpeza | 43.912 | 2.652 | 46.564 |
| Mencionam a capitalização na ementa | 31.375* | 2.020* | 33.395* |

\* Decisões com posição ou menção classificável, sem contar as marcadas como `nao_menciona`.

## 2. Quanto a classificação automática acerta

| Etapa | Tese: acerto geral | Resultado: acerto geral |
|---|---|---|
| Regras iniciais, antes do ajuste | 33% | 71% |
| Desenvolvimento, depois do ajuste | 88% (IC 78–94%) | 90% |
| **Teste, com regras congeladas** | **56% (IC 41–69%)** | **74% (IC 58–86%)** |

Detalhe do teste para a tese (precisão é quantos acertos há quando a regra dá aquele rótulo):

| Rótulo automático | Precisão | IC 95% |
|---|---|---|
| `licita` | **100%** | 80–100% |
| `ilicita` | 33% | 15–58% |
| `sem_posicao` | 33% | 15–58% |

**O que isso ensina.** Medida nos mesmos casos usados para ajustar as regras, a qualidade parecia alta (88%). Numa amostra nova, caiu para 56%. É o **sobreajuste** visto na aula de modelos preditivos. Uma regra que nunca foi testada fora dos casos de ajuste não é confiável. O rótulo `licita` é seguro. Já `ilicita` precisa de leitura humana: a maior parte dos erros vem de ementas que só **enunciam** a regra geral (por exemplo, a vedação da Súmula 121) antes de concluir pela licitude.

No resultado do recurso, as categorias de dispositivo claro (não provido, parcial, misto, não conhecido) acertaram 100% no teste. Os erros ficaram em `indeterminado` e `provido`.

## 3. Posição dos tribunais, com correção pelo erro medido

| Recorte | Admite (bruto) | **Admite (corrigido)** | Afasta (bruto) | **Afasta (corrigido)** |
|---|---:|---:|---:|---:|
| TJSP | 85,8% | **92,3%** | 8,0% | **3,5%** |
| TJCE | 90,1% | **94,4%** | 7,0% | **2,7%** |
| Total | 86,1% | **92,4%** | 8,0% | **3,4%** |

A contagem bruta **superestima a ilicitude em mais que o dobro**. A posição ficou estável entre 2015 e 2021, com 92% a 94% de decisões que admitem a capitalização (veja `figuras/tese_por_ano_tjsp.png`).

## 4. Câmaras do TJSP, só em casos bancários (mínimo de 30 decisões distintas)

**Textos repetidos removidos.** Julgamentos em lote repetem a mesma ementa. Contamos cada texto uma vez por câmara: **22%** das decisões bancárias eram repetidas (na 31ª Câmara, 39%). Com isso, 2 câmaras caíram abaixo do mínimo de 30 e saíram do ranking (21ª e 29ª Extraordinárias).

| Câmaras que mais afastam | Admite | IC 95% | Câmaras que mais admitem | Admite | IC 95% |
|---|---:|---|---|---:|---|
| 36ª Dir. Privado (n = 189) | 55% | 48–62% | 23ª Extraord. (n = 34) | 97% | 85–99% |
| 35ª Dir. Privado (n = 147) | 71% | 64–78% | 22ª Extraord. (n = 68) | 96% | 88–98% |
| 16ª Extraord. (n = 39) | 74% | 59–85% | 32ª Dir. Privado (n = 245) | 92% | 88–95% |
| 31ª Dir. Privado (n = 132) | 76% | 68–82% | 18ª Dir. Privado (n = 948) | 92% | 90–93% |
| 19ª Dir. Privado (n = 1.083) | 78% | 75–80% | 25ª Dir. Privado (n = 224) | 92% | 87–95% |

**O que mudou com a correção.** A 31ª Câmara passou de 64% para 76%: seus casos repetidos eram quase todos de afastamento, e pareciam mais numerosos do que eram. A 36ª continua a que mais afasta. A amplitude entre câmaras ficou em 55% a 97%.

Aqui a taxa usa o rótulo `licita`, que teve 100% de precisão no teste. Como a sensibilidade desse rótulo é de cerca de 52%, o valor absoluto fica subestimado, mas a **ordem** entre as câmaras se mantém. Esta é a base empírica para a skill perfil-julgador: o órgão julgador pesa mais do que qualquer outra variável.

**Confusão evitada.** Sem filtrar o assunto, a 1ª e a 8ª Câmaras pareciam as mais "rigorosas". Na verdade, elas julgam sobretudo promessa de compra e venda (79% e 91% dos casos).

## 5. Resultado das apelações

| Resultado | n | % |
|---|---:|---:|
| Não provido | 21.119 | 51% |
| Parcial | 13.725 | 33% |
| Provido | 2.849 | 7% |
| Não conhecido | 1.280 | 3% |
| Indeterminado | 1.123 | 3% |
| Anulada | 869 | 2% |
| Misto | 402 | 1% |

## 6. Modelo preditivo, só com dados de capa

| Métrica (25% de teste, n = 7.850) | Valor |
|---|---|
| Linha de base (chutar sempre "admite") | acerto de 91,5% |
| Acerto do modelo | 64,0% |
| AUC no teste / na validação cruzada | 0,68 / 0,67 |
| Precisão para "admite" | 94,6% |
| Sensibilidade para "afasta" | 60,5% |

**Leitura honesta.** O modelo **não supera a linha de base em acerto**, porque a classe "admite" domina (91,5%). Ele tem uma utilidade diferente: ordenar o risco. Com AUC de 0,68, encontra 60% das decisões que afastam a capitalização. A variável mais importante é a **câmara** (queda de AUC de 0,091 quando embaralhada), seguida do assunto (0,048). Ano, classe e tribunal quase não pesam. Os rótulos usados no treino têm erro, o que limita qualquer modelo.

## 7. Financiamento estudantil (FIES e crédito educativo)

Há 10 decisões, todas do TJSP. As 5 que tratam da capitalização em revisional de FIES (de 2020; 13ª, 14ª, 17ª, 21ª e 22ª Câmaras) a **admitem**: aplicam a Lei 10.260/2001, alterada pela MP 517/2010 e pela Lei 12.431/2011, e exigem previsão contratual expressa. A lista está em `resultados/tabelas/financiamento_estudantil.csv`.

Atenção: o FIES tem regime legal próprio. Um crédito estudantil privado, sem lastro no FIES, não se confunde com ele, e a base não traz nenhum caso desse tipo. Para uma tese sobre crédito estudantil privado, é preciso outra pesquisa, focada nesse recorte.

## 8. Limitações

- A ABJ selecionou as decisões por palavra-chave na ementa; o inteiro teor não foi analisado.
- A validação teve um revisor só, e as amostras são pequenas (os intervalos são largos).
- O período vai até 2021; a jurisprudência posterior não está na base.
- Os resultados descrevem o passado e não garantem o resultado de um caso concreto.
