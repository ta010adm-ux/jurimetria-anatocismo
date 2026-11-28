"""Regras de classificação por frases da ementa.

Técnica copiada do estudo "justica-gratuita" da ABJ (abjur/levantamentos):
em vez de pedir a um modelo que "leia" a decisão, procuramos frases
padronizadas que os tribunais usam para registrar o resultado.

Duas classificações:
- resultado do recurso: provido, parcial, nao_provido, nao_conhecido, misto, indeterminado
- tese sobre a capitalização de juros: licita, ilicita, mista, sem_posicao

Toda regra é verificada depois numa amostra lida à mão (scripts 3 e 4).
"""
import re
import unicodedata


def normalizar(texto: str) -> str:
    """Minúsculas, sem acentos e com espaços simples."""
    if not isinstance(texto, str):
        return ""
    texto = re.sub(r"_x000[dD]_", " ", texto)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto.lower()).strip()


def _re(padrao: str) -> re.Pattern:
    return re.compile(padrao)


# ---------------------------------------------------------------- resultado
RECURSO = r"(recurso|recursos|apelo|apelos|apelacao|apelacoes|agravo|inconformismo|pedido recursal)"

RES_PARCIAL = _re(
    r"parcialmente provid|provid[oa]s? (em|na) parte|parcial provimento|provimento parcial|provimento em parte"
    r"|deram parcial|dou parcial|da-se parcial|dado parcial|parcialmente acolhid"
)
RES_NAO_CONHECIDO = _re(r"(recurso|apelo|apelacao|agravo|embargos)[^.;]{0,30}nao conhecid|nao conhec(o|eram|ido) d[oa]|nao conhecimento")
RES_ANULADA = _re(r"sentenca anulada|anula(da|r|-se) (a )?sentenca|anulo a sentenca|sentenca cassada|cassada a sentenca")
RES_NAO_PROVIDO = _re(
    rf"{RECURSO}[^.;]{{0,40}}(nao provid|improvid|desprovid)"
    r"|nego provimento|negaram provimento|negado provimento|nega-se provimento|negar provimento|desprovimento|(recurso|apelo) deprovid"
    r"|(desprovid|improvid)[oa]s? (o|os|a) (recurso|apelo|apelac)|na porcao improvid"
    r"|embargos (de declaracao )?(rejeitad|desacolhid)|rejeito os embargos|rejeitaram os embargos"
    r"|(sentenca|decisao) (mantida|confirmada)|mantida a (sentenca|decisao)|mantem-se a (sentenca|decisao)"
)
RES_PROVIDO = _re(
    rf"{RECURSO}[^.;]{{0,40}}(?<!im)(?<!nao )(?<!des)provid[oa]"
    r"|dou provimento|deram provimento|dado provimento|da-se provimento|dar provimento"
    r"|embargos (de declaracao )?acolhid|acolho os embargos|acolheram os embargos"
    r"|sentenca reformada|reforma da sentenca"
)


def classificar_resultado(ementa: str) -> str:
    t = normalizar(ementa)
    if not t:
        return "indeterminado"
    parcial = bool(RES_PARCIAL.search(t))
    nao_prov = bool(RES_NAO_PROVIDO.search(t))
    # retira os trechos negativos antes de procurar "provido", para "nao provido" nao contar como provido
    t_sem_neg = re.sub(r"(nao |im|des)provid[oa]s?", " ", t)
    prov = bool(RES_PROVIDO.search(t_sem_neg))
    nao_conh = bool(RES_NAO_CONHECIDO.search(t))
    if RES_ANULADA.search(t) and not nao_prov:
        return "anulada"  # sentenca anulada (mesmo que o recurso conste como "provido para esse fim")
    if parcial and not (prov or nao_prov):
        return "parcial"
    if parcial:
        return "parcial"  # parcial prevalece: a parte provida torna o resultado parcial
    if prov and nao_prov:
        partes_distintas = re.search(r"(recurso|apelo|apelacao|agravo)s? d[oa]s? (autor|autora|reu|re|requerente|requerid|banco|instituicao|financeira|embargante|embargad|apelante|apelad)[^.;]{0,60}(recurso|apelo|apelacao|agravo)?s? d[oa]s? (autor|autora|reu|re|requerente|requerid|banco|instituicao|financeira|embargante|embargad|apelante|apelad)", t) or re.search(r"recursos? d[oa]s? (autor|autora|reu|re|banco|financeira)[^.;]{0,30}(provid|improvid|desprovid)[^.;]{0,20}(e|,) (o|a)? ?(d[oa]s?) (autor|autora|reu|re|banco|financeira)", t)
        if not partes_distintas or re.search(r"n(ess|est)a parte|na parte|nesse (tocante|ponto|aspecto)|neste (topico|ponto|aspecto)", t):
            return "parcial"  # mesmo recurso provido numa parte e desprovido em outra
        return "misto"  # ex.: "recurso do autor provido e do reu nao provido"  # ex.: "recurso do autor provido e do reu nao provido"
    if prov:
        return "provido"
    if nao_prov:
        return "nao_provido"
    if nao_conh:
        return "nao_conhecido"
    if RES_ANULADA.search(t):
        return "anulada"
    return "indeterminado"


# ---------------------------------------------------------------- tese
# As ementas encadeiam tópicos separados por ". " " - " " – " ";". Para não
# misturar a conclusão sobre um encargo com a de outro (ex.: "Capitalização -
# Admissibilidade - Comissão de permanência - Ausência de contratação"),
# avaliamos cada trecho que fala de capitalização junto com o trecho seguinte.
MENCIONA_CAPITALIZACAO = _re(r"capitaliza|anatocismo|juros compostos|juros sobre juros")
SEPARADORES = re.compile(r"\s[-\u2013\u2014]\s|\s[-\u2013\u2014]|[-\u2013\u2014]\s|\.\s|;|:\s")

ILICITA = _re(
    r"vedad|vedac|\bilegal\b|ilegalidade|ilicit|abusiv|afastad|afastament|afastar|indevid|irregular|proibid|exclusao|excluid|expurg|expungid|decot"
    r"|nao (expressamente )?(pactuad|contratad|previst|admitid|autorizad|permitid|demonstrad|comprovad)"
    r"|(ausencia|inexistencia|falta) de (pactuacao|previsao|contratacao|clausula|prova)"
    r"|sem (pactuacao|previsao|contratacao)|impossibilidade"
    r"|ocorrencia de anatocismo|pratica de anatocismo|anatocismo (configurado|caracterizado|verificado|reconhecido|comprovado)|caracterizacao de anatocismo"
)
LICITA = _re(
    r"admitid|admissib|admissivel|admite|admissao|permitid|permite|possibilidade|possivel|\blicit|licitude|regularidade|regular\b|cabivel|autoriza|devida"
    r"|(?<!nao )(?<!sem )(?<!de )(expressamente )?(pactuad|contratad|previst|convencionad)|pactuacao expressa|expressa pactuacao|previsao (contratual|expressa)|compatibilidade|constitucionalidade"
    r"|inocorr|inexist|nao ocorr|nao (ha|houve|implica|configura|caracteriza|se verifica|padece|se confunde)|ausencia de (ilegalidade|abusividade|anatocismo)"
    r"|duodecuplo|sumulas? (n[o.]? ?)?(539|541)|(539|541) do (stj|superior)|\bvalida|validade|legitim"
)
NEUTRALIZA = _re(r"(?<!in)admissibilidade (do|da) (recurso|apelo|apelacao)")
# palavras que, perto de um termo de ilicitude, invertem o sentido:
# "ilegalidade - inexistencia", "nao padece de ilegalidade", "tampouco e proibido",
# "descabimento da pretensao de afastar", "anatocismo inocorrente"
NEGA = _re(
    r"inexist|inocorr|nao ocorr|nao (ha|houve|se verifica|padece|configura|caracteriza|implica|se confunde|ostenta|merece)"
    r"|tampouco|ausencia de|ausente|descabi|improced|nao verificad|nao configurad|nao caracterizad|nao reconhecid|nao comprovad|afasta(da|-se) a (alegacao|tese)"
    r"|pretens[a-z]* (revisional|de afastar|de excluir)|alegac|sustenta|aduz|inconformismo|impugn"
)
# regra geral seguida de excecao ("e vedada..., ainda que convencionada - a unica excecao...") nao e conclusao
GENERICA = _re(r"ainda que (expressamente )?convencionad|unica excecao|ate 3[01]/0?3/2000|anteriores? a (mp|medida provisoria)|antes da (mp|medida provisoria)")
# conclusao inequivoca de ilicitude da capitalizacao mensal
ILICITA_FORTE = _re(
    r"capitalizac[a-z]* (mensal )?(decotad|afastad|expungid|excluid|vedad)|(decot|afast|expung|exclu)[a-z]* a capitalizac[a-z]* mensal"
    r"|(apenas|somente|so) (a )?(capitalizac[a-z]* )?(anual|em periodicidade anual)|permitida a (capitalizac[a-z]* )?anual|autorizada a capitalizac[a-z]* anua"
    r"|capitalizac[a-z]* anual[^.;]{0,40}(art|artigo)\.? 591"
)


def _sinais(janela: str):
    """Retorna lista de (posicao, polaridade) com +1 = licita e -1 = ilicita."""
    out = []
    for m in LICITA.finditer(janela):
        out.append((m.start(), +1))
    for m in ILICITA.finditer(janela):
        viz = janela[max(0, m.start() - 45): m.end() + 45]
        out.append((m.start(), +1 if NEGA.search(viz) else -1))
    return sorted(out)


def classificar_tese(ementa: str) -> str:
    """licita = o tribunal NAO reconheceu capitalizacao ilicita (permitida, pactuada ou inexistente);
    ilicita = o tribunal afastou, vedou ou limitou a capitalizacao (ex.: so anual);
    sem_posicao = a ementa fala do tema mas nao traz conclusao reconhecivel."""
    t = normalizar(ementa)
    if not MENCIONA_CAPITALIZACAO.search(t):
        return "nao_menciona"
    if ILICITA_FORTE.search(t):
        return "ilicita"
    trechos = [x.strip() for x in SEPARADORES.split(t) if x and x.strip()]
    sinais = []
    for k, trecho in enumerate(trechos):
        if not MENCIONA_CAPITALIZACAO.search(trecho):
            continue
        janela = NEUTRALIZA.sub(" ", " ".join(trechos[k:k + 3]))
        g = GENERICA.search(janela)
        if g:  # descarta a regra geral e fica so com o que vem depois dela
            janela = janela[g.end():]
        sinais += _sinais(janela)
    if not sinais:
        return "sem_posicao"
    soma = sum(p for _, p in sinais)
    if soma > 0:
        return "licita"
    if soma < 0:
        return "ilicita"
    return "licita" if sinais[-1][1] > 0 else "ilicita"


CPF = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
CNPJ = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")


def anonimizar(texto: str) -> str:
    """Remove números de CPF e CNPJ que apareçam no texto (cuidado de LGPD)."""
    if not isinstance(texto, str):
        return texto
    return CNPJ.sub("[CNPJ]", CPF.sub("[CPF]", texto))
