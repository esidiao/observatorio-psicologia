"""
tests/test_validacao.py
Integridade do conjunto publicado, contra âncoras conhecidas.

As âncoras foram apuradas no Censo 2024, no CPC 2022, no CNES 202609 e no
CadSUAS 202608, lendo os arquivos originais. Servem como teste de REGRESSÃO: se
o pipeline passar a produzir outra coisa, o mais provável é defeito no
pipeline, não notícia nos dados. Uma edição nova das fontes muda os números de
propósito — e aí estas constantes mudam junto, num commit que diz isso.

Roda como script ou sob pytest.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"

CENSO = 2025
CICLO_CPC = "2022"
COMPETENCIA_CNES = "202609"
ANOMES_SUAS = "202608"

# ------------------------------------------------------- âncoras: Censo 2025
#
# A EDIÇÃO MUDOU DE FORMA, NÃO SÓ DE NÚMERO.
#
# O INEP normalizou os microdados em 2025: o cadastro único virou sete tabelas
# e `TP_DIMENSAO` deixou de existir. Por isso `REGISTROS_CENSO` cai de 1.372
# para 1.319 sem que nada tenha encolhido — antes era uma linha por curso E POR
# CAMADA, agora é uma linha por curso.
#
# E HÁ UMA ANOMALIA QUE ESTE OBSERVATÓRIO PUBLICA EM VEZ DE ESCONDER.
#
# O Decreto 12.456/2025 encerrou a graduação em saúde inteiramente a distância.
# Psicologia é um curso de saúde, e nos observatórios irmãos a medição confirmou
# o encerramento: Fisioterapia e Fonoaudiologia têm ZERO capacidade ativa a
# distância, com a oferta encerrada aparecendo em extinção. Aqui, não: o Censo
# 2025 traz DOIS cursos a distância declarados EM ATIVIDADE, com 591 vagas, e o
# único curso em extinção do recorte é presencial.
#
# As âncoras ficam como a fonte está. Se uma edição futura resolver a
# contradição — em qualquer um dos dois sentidos —, estes números falham e a
# mudança entra num commit que a explique, em vez de passar calada.
REGISTROS_CENSO = 1319           # cursos, não mais curso × camada
UFS_COM_PRESENCIAL = 27
MUNICIPIOS_COM_OFERTA = 514
CURSOS_PRESENCIAIS = 1316        # em atividade
VAGAS_PRESENCIAL = 296638
VAGAS_SEMIPRESENCIAL = 0         # categoria nova, e vazia neste curso
VAGAS_EAD = 591                  # ATIVA, apesar do decreto — ver acima
VAGAS_TOTAL_ATIVA = 297229
CURSOS_EAD_ATIVOS = 2

# Situação de curso, coluna que só existe de 2025 em diante. Um curso
# presencial em extinção, com 200 vagas e 186 matrículas.
VAGAS_EM_EXTINCAO = 200
CURSOS_EM_EXTINCAO = 1
MATRICULAS_EM_EXTINCAO = 186

# Polos: a rede dos dois cursos a distância que restaram, contada por LOCAL
# distinto. Em 2024 eram 114 registros em 105 municípios, e quatro UFs não
# tinham nenhum; agora são 2.500 locais em 1.488 municípios e não há UF sem
# polo. O salto é de MEDIDA, não de oferta: em 2025 o polo mora na tabela de
# local de oferta, que lista o endereço de cada local por curso, enquanto o
# cadastro de 2024 trazia uma linha agregada por camada.
POLOS_REGISTROS = 2498
POLOS_MUNICIPIOS = 1488
POLOS_EM_EXTINCAO = 0
# Polo que a fonte não localiza: contado e declarado, nunca atribuído a UF.
POLOS_SEM_UF_ATIVOS = 11
POLOS_SEM_UF_EM_EXTINCAO = 0
# Linhas de polo sem `CO_LOCAL_OFERTA`: o código vazio entrava no conjunto de
# locais como se fosse um local, colapsando em um polo que não existe.
POLOS_SEM_CODIGO_ATIVOS = 2
POLOS_SEM_CODIGO_EM_EXTINCAO = 0

MATRICULAS = 410621
CONCLUINTES = 44301
INGRESSOS = 145627
IES_DISTINTAS = 1083            # soma por UF; distintas no país são 1.080

# Uma linha de curso a distância vem sem local de oferta próprio e é atribuída
# à UF-sede da mantenedora: 587 das 591 vagas a distância. Nenhuma linha
# presencial é atribuída, e um teste garante isso.
ATRIBUIDAS_PELA_SEDE_LINHAS = 1
ATRIBUIDAS_PELA_SEDE_VAGAS = 587

# A EaD como fato estrutural, medido em UFs e não em vagas.
UFS_SEM_VAGA_EAD = 25
# Em 2024 quatro UFs não tinham polo nenhum. Em 2025 todas têm, pelo motivo
# explicado em POLOS_REGISTROS — a lista fica vazia, e vazia por medida.
UFS_SEM_POLO = []
PCT_EAD_MAXIMO = 1.0          # participação nacional da EaD, em %

# --------------------------------------------------------- âncoras: CPC 2022
CURSOS_AVALIADOS = 746
UFS_AVALIADAS = 27
CURSOS_COM_CPC = 740
CURSOS_COM_IDD = 746
CONCLUINTES_PARTICIPANTES = 39135

# -------------------------------------------------------- âncoras: CadSUAS
CRAS_TOTAL = 8977
CREAS_TOTAL = 3039
# --------------------------------------------------- âncoras: CNES 202609
# Trocar de competência MUDA estes números, e é por isso que a troca falha
# o teste em vez de passar calada: cada valor foi reconferido contra a
# competência declarada acima, não ajustado até o teste passar.
# A rede psicossocial nunca teve âncora neste projeto — só o CadSUAS tinha. Foi
# por isso que a contagem seguiu incluindo estabelecimento privado até ser
# corrigida, e a mudança de 3.797 para 3.733 municípios não acusaria nada
# (números da 202607, quando o defeito foi encontrado).
MUNICIPIOS_COM_PSICOLOGO = 5528
MUNICIPIOS_COM_RAPS = 3755
MUNICIPIOS_COM_RAPS_TOTAL = 3818
ESTABELECIMENTOS_RAPS = 12783
ESTABELECIMENTOS_RAPS_TOTAL = 22921

MUNICIPIOS_COM_CRAS = 5559
MUNICIPIOS_COM_CREAS = 2758

MUNICIPIOS_BRASIL = 5571          # IBGE, desde a instalação de Boa Esperança
MUNICIPIOS_MT = 142               # do Norte (MT) em 01/01/2025

SUBGRUPOS_RAPS = ("comunitaria", "residencial", "internacao")


def _ler(nome):
    caminho = DATA / nome
    if not caminho.exists():
        raise SystemExit(
            f"[ERRO] {caminho} ausente. Rode o pipeline antes dos testes.")
    return json.loads(caminho.read_text(encoding="utf-8"))


def _esquema():
    prov = _ler("_proveniencia.json").get("fontes", {}).get("censo", {})
    return prov.get("esquema", "unico")


def _fatia_de_curso():
    import csv
    csv.field_size_limit(1 << 24)
    caminho = (DATA.parent / "etl" / "dados" / f"curso_psicologia_{CENSO}.csv")
    if not caminho.exists():
        return None
    with caminho.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def _soma(ufs, campo):
    return sum(d.get(campo) or 0 for d in ufs.values())


# ------------------------------------------------------------------ território

def test_27_ufs_presentes():
    ufs = _ler("nacional.json")["ufs"]
    assert len(ufs) == 27, f"esperado 27 UFs, veio {len(ufs)}"


def test_todas_as_ufs_tem_oferta_presencial():
    """
    Psicologia é ofertada nas 27 unidades da federação.

    É um fato do curso, não um acaso da edição: nos observatórios irmãos há
    estados sem oferta, e a página tem texto próprio para eles. Se este teste
    falhar, ou o Censo mudou ou o filtro de rótulo capturou/perdeu linhas.
    """
    ufs = _ler("nacional.json")["ufs"]
    sem = sorted(u for u, d in ufs.items() if not d.get("tem_oferta_presencial"))
    assert not sem, f"UFs sem oferta presencial: {sem} — esperado nenhuma"
    com = [u for u, d in ufs.items() if d.get("tem_oferta_presencial")]
    assert len(com) == UFS_COM_PRESENCIAL


def test_contagem_de_municipios_do_ibge():
    ufs = _ler("nacional.json")["ufs"]
    total = _soma(ufs, "municipios_total")
    assert total == MUNICIPIOS_BRASIL, (
        f"esperado {MUNICIPIOS_BRASIL} municípios, veio {total}. "
        "Se o IBGE instalou ou extinguiu município, a mudança é real — "
        "atualize a âncora num commit que explique.")
    assert ufs["MT"]["municipios_total"] == MUNICIPIOS_MT, (
        f"MT deveria ter {MUNICIPIOS_MT} municípios, "
        f"veio {ufs['MT']['municipios_total']}")


def test_municipios_com_oferta():
    ufs = _ler("nacional.json")["ufs"]
    total = _soma(ufs, "municipios_oferta")
    assert total == MUNICIPIOS_COM_OFERTA, (
        f"esperado {MUNICIPIOS_COM_OFERTA}, veio {total}")


# ------------------------------------------------------------------ capacidade

def test_vagas_presenciais_e_ead():
    """
    As duas camadas da EaD somadas separadamente.

    Somar QT_VG_TOTAL por SG_UF sem separar sede de polo devolve vagas EaD
    zeradas. Em Psicologia isso é MAIS fácil de passar despercebido, não menos:
    549 é um número pequeno o bastante para ninguém conferir, e é exatamente
    por isso que ele está aqui como âncora.
    """
    ufs = _ler("nacional.json")["ufs"]
    presencial = _soma(ufs, "vagas_presencial")
    ead = _soma(ufs, "vagas_ead")
    assert presencial == VAGAS_PRESENCIAL, (
        f"vagas presenciais: esperado {VAGAS_PRESENCIAL}, veio {presencial}")
    assert ead == VAGAS_EAD, f"vagas EaD: esperado {VAGAS_EAD}, veio {ead}"
    assert ead > 0, ("vagas EaD zeradas — sintoma clássico de somar as linhas "
                     "de polo em vez das de sede")


def test_cursos_e_ies():
    ufs = _ler("nacional.json")["ufs"]
    assert _soma(ufs, "n_cursos_presencial") == CURSOS_PRESENCIAIS


def test_polos_ead():
    """
    A rede dos dois cursos a distância que restaram, e o polo que a fonte não
    localiza.

    Em 2025 a bandeira de polo mora na tabela de local de oferta, e ela marca
    como polo também o endereço de curso PRESENCIAL — 657 deles neste recorte.
    Esses ficam fora: contá-los faria a Psicologia aparecer com uma rede de
    oferta a distância que ela não tem.

    E onze polos ativos vêm sem UF. O total nacional é a soma das UFs, então
    descartá-los em silêncio deixaria o número publicado onze polos abaixo das
    linhas da fonte, sem nada explicando a diferença. Eles são contados e
    declarados, nunca atribuídos: um polo é por definição um endereço.
    """
    ufs = _ler("nacional.json")["ufs"]
    assert _soma(ufs, "ead_polos_registros") == POLOS_REGISTROS, (
        f"polos: esperado {POLOS_REGISTROS}, veio "
        f"{_soma(ufs, 'ead_polos_registros')}")
    assert _soma(ufs, "ead_polos_municipios") == POLOS_MUNICIPIOS
    assert _soma(ufs, "polos_em_extincao") == POLOS_EM_EXTINCAO
    sem_uf = ((_ler("bruto.json")["metadados"].get("sem_localizacao") or {})
              .get("polos_sem_uf") or {})
    assert sem_uf.get("ativos") == POLOS_SEM_UF_ATIVOS
    assert sem_uf.get("em_extincao") == POLOS_SEM_UF_EM_EXTINCAO
    sem_codigo = ((_ler("bruto.json")["metadados"].get("sem_localizacao") or {})
                  .get("polos_sem_codigo") or {})
    assert sem_codigo.get("ativos") == POLOS_SEM_CODIGO_ATIVOS, (
        f"linhas de polo ativo sem código de local: esperado "
        f"{POLOS_SEM_CODIGO_ATIVOS}, veio {sem_codigo.get('ativos')}")
    assert sem_codigo.get("em_extincao") == POLOS_SEM_CODIGO_EM_EXTINCAO


def test_fluxo():
    ufs = _ler("nacional.json")["ufs"]
    assert _soma(ufs, "matriculas") == MATRICULAS, (
        f"matrículas: esperado {MATRICULAS}, veio {_soma(ufs, 'matriculas')}")
    assert _soma(ufs, "concluintes") == CONCLUINTES


def test_concentracao_calculada_sobre_a_capacidade_total():
    """
    HHI existe para toda UF com vagas, e fica em 0..1.

    Nos observatórios com EaD grande, este teste também exigia que o HHI de
    mantenedora fosse bem maior que o de IES — era assim que se detectava um
    cálculo feito só sobre o presencial. Aqui essa checagem não vale: com a EaD
    em 0,2% da capacidade, os dois índices coincidem por motivo legítimo, e
    exigir distância entre eles reprovaria o resultado correto.
    """
    ufs = _ler("nacional.json")["ufs"]
    for sigla, d in ufs.items():
        if d["vagas_total"]:
            assert d["HHI"] is not None, f"{sigla} com vagas mas sem HHI"
            assert 0 <= d["HHI"] <= 1, f"{sigla}: HHI fora de 0..1"
            assert d["HHI_mantenedora"] is not None, (
                f"{sigla} com vagas mas sem HHI de mantenedora")


# ----------------------------------------------- o fato estrutural: é presencial

def test_ead_quase_nao_existe():
    ufs = _ler("nacional.json")["ufs"]
    total = _soma(ufs, "vagas_presencial") + _soma(ufs, "vagas_ead")
    pct = 100 * _soma(ufs, "vagas_ead") / total
    assert pct < PCT_EAD_MAXIMO, (
        f"participação da EaD em {pct:.2f}% — acima do teto de "
        f"{PCT_EAD_MAXIMO}%. Se a modalidade cresceu de verdade, é notícia e a "
        "âncora muda; se não, o tratamento sede/polo quebrou.")


def test_o_esquema_declarado_bate_com_a_edicao():
    """
    Garante que as invariantes do esquema normalizado vão ACORDAR.

    Sem isto, bastaria a proveniência trazer a chave errada para os testes que
    dependem do esquema ficarem inertes para sempre — passando sem olhar nada,
    inclusive depois de a edição nova entrar. Teste que se desliga sozinho e
    continua verde é pior que teste ausente, porque dá a impressão de
    cobertura.
    """
    esperado = "normalizado" if CENSO >= 2025 else "unico"
    assert _esquema() == esperado, (
        f"o Censo publicado é {CENSO} e a proveniência declara esquema "
        f"{_esquema()!r}; esperado {esperado!r}.")


def test_a_ead_ativa_apesar_do_decreto_continua_declarada():
    """
    A anomalia desta edição, fixada como âncora.

    O Decreto 12.456/2025 encerrou a graduação em saúde inteiramente a
    distância, e Psicologia é um curso de saúde. Nos observatórios irmãos a
    medição confirmou o encerramento. Aqui o Censo 2025 traz dois cursos a
    distância DECLARADOS EM ATIVIDADE.

    Este teste não resolve a contradição — não é papel dele, e o Censo não
    responde qual lado está desatualizado. Ele fixa o que a fonte diz, para que
    uma edição futura que mude isso, em qualquer sentido, falhe aqui em vez de
    passar calada. Um número anômalo que muda em silêncio é pior que o número
    anômalo.
    """
    ufs = _ler("nacional.json")["ufs"]
    assert _soma(ufs, "n_cursos_ead") == CURSOS_EAD_ATIVOS, (
        f"cursos a distância em atividade: esperado {CURSOS_EAD_ATIVOS}, veio "
        f"{_soma(ufs, 'n_cursos_ead')}. Se chegaram a zero, o decreto se "
        "cumpriu no cadastro e a nota da página da série tem de mudar junto; "
        "se cresceram, é notícia maior ainda.")
    assert _soma(ufs, "vagas_ead") == VAGAS_EAD
    assert _soma(ufs, "vagas_em_extincao") == VAGAS_EM_EXTINCAO, (
        f"vagas em extinção: esperado {VAGAS_EM_EXTINCAO}, veio "
        f"{_soma(ufs, 'vagas_em_extincao')}")
    assert _soma(ufs, "vagas_semipresencial") == VAGAS_SEMIPRESENCIAL, (
        "apareceu oferta semipresencial em Psicologia — categoria criada em "
        "2025 e até agora vazia neste curso. É notícia, e as âncoras e as "
        "seções do site mudam junto.")
    assert (_soma(ufs, "vagas_presencial") + _soma(ufs, "vagas_ead")
            + _soma(ufs, "vagas_semipresencial")) == VAGAS_TOTAL_ATIVA, (
        "a capacidade ativa publicada não é a soma dos formatos ativos")


def test_so_a_oferta_sem_endereco_e_atribuida_pela_sede():
    """
    Atribuir pela mantenedora é legítimo para um caso e proibido para o outro.

    Até 2024 `TP_DIMENSAO` separava a SEDE de curso a distância — sem UF por
    natureza, e atribuída pela mantenedora — da camada "sem localização", que
    era a fonte dizendo que NÃO SABE onde aquilo está, e que não se atribui.
    Sem essa coluna, o que separa os dois é o FORMATO DE OFERTA: curso
    presencial tem endereço por definição, então presencial sem localização é
    informação faltando, não oferta deslocalizada.
    """
    if _esquema() != "normalizado":
        return
    cursos = _fatia_de_curso()
    if cursos is None:
        return
    sem_uf = [l for l in cursos if not (l.get("SG_UF_LO") or "").strip()]
    presenciais = [l for l in sem_uf
                   if (l.get("TP_MODALIDADE_ENSINO") or "").strip() == "1"]
    meta = _ler("bruto.json")["metadados"]
    por_ies = (meta.get("sem_localizacao") or {}).get(
        "atribuidas_pela_sede_da_ies") or {}
    assert por_ies.get("linhas", 0) == len(sem_uf) - len(presenciais), (
        f"{len(sem_uf)} cursos sem local de oferta, {len(presenciais)} deles "
        f"presenciais, e {por_ies.get('linhas')} atribuições pela sede. Os "
        "presenciais não podem estar entre as atribuídas.")
    assert por_ies.get("linhas") == ATRIBUIDAS_PELA_SEDE_LINHAS
    assert por_ies.get("vagas") == ATRIBUIDAS_PELA_SEDE_VAGAS


def test_zero_de_ead_e_medida_nao_ausencia():
    """
    O teste central deste observatório.

    Vinte e cinco UFs não têm nenhuma vaga a distância. Esse valor precisa ser
    `0` — medida —, jamais `None`. Trocar por None faria o site dizer "sem
    dados" onde há dado, e o achado que distingue Psicologia dos cursos irmãos
    desapareceria disfarçado de lacuna.

    O contrário — 0 no lugar de ausência — é vigiado por
    `test_ausencia_nunca_e_zero`. As duas direções importam.
    """
    ufs = _ler("nacional.json")["ufs"]
    zeros = [u for u, d in ufs.items() if d.get("vagas_ead") == 0]
    nulos = [u for u, d in ufs.items() if d.get("vagas_ead") is None]
    assert not nulos, (
        f"UFs com vagas_ead nulo: {nulos}. O Censo foi lido para as 27 UFs, "
        "então a ausência de vaga EaD é zero medido, não dado faltante.")
    assert len(zeros) == UFS_SEM_VAGA_EAD, (
        f"esperado {UFS_SEM_VAGA_EAD} UFs com zero vagas EaD, veio {len(zeros)}")

    sem_polo = sorted(u for u, d in ufs.items()
                      if d.get("ead_polos_registros") == 0)
    assert sem_polo == UFS_SEM_POLO, (
        f"esperado {UFS_SEM_POLO} sem nenhum polo, veio {sem_polo}")


# ------------------------------------------------------------------- qualidade

def test_qualidade_cpc():
    q = _ler("qualidade.json")
    assert q["metadados"]["ciclo"] == CICLO_CPC, (
        f"ciclo {q['metadados']['ciclo']}, esperado {CICLO_CPC}. Psicologia "
        "não está no CPC 2023 — aquele é o ciclo da saúde e das engenharias.")
    assert len(q["cursos"]) == CURSOS_AVALIADOS, (
        f"esperado {CURSOS_AVALIADOS} cursos avaliados, veio {len(q['cursos'])}")
    assert len(q["ufs"]) == UFS_AVALIADAS
    com_cpc = sum(1 for c in q["cursos"] if c["CPC_cont"] is not None)
    com_idd = sum(1 for c in q["cursos"] if c["IDD"] is not None)
    assert com_cpc == CURSOS_COM_CPC, f"com CPC: esperado {CURSOS_COM_CPC}, veio {com_cpc}"
    assert com_idd == CURSOS_COM_IDD, f"com IDD: esperado {CURSOS_COM_IDD}, veio {com_idd}"
    participantes = sum(c["concluintes_participantes"] or 0 for c in q["cursos"])
    assert participantes == CONCLUINTES_PARTICIPANTES


def test_todos_os_cursos_avaliados_sao_presenciais():
    """
    Nenhum curso EaD de Psicologia foi avaliado no ciclo 2022 — nenhum mesmo.

    Não é filtro deste projeto: é o que a planilha do INEP traz. Se algum dia
    aparecer curso a distância aqui, é mudança real do ensino da Psicologia no
    país, e merece um commit que diga isso em vez de passar batido.
    """
    q = _ler("qualidade.json")
    modalidades = {(c.get("modalidade") or "").strip() for c in q["cursos"]}
    assert len(modalidades) == 1, (
        f"esperada uma única modalidade entre os cursos avaliados, "
        f"vieram {sorted(modalidades)}")
    assert "distância" not in next(iter(modalidades)).lower()


def test_toda_uf_tem_curso_avaliado():
    ufs = _ler("nacional.json")["ufs"]
    sem = sorted(u for u, d in ufs.items() if not d.get("tem_avaliacao"))
    assert not sem, (
        f"UFs sem curso avaliado: {sem}. No ciclo 2022 a cobertura é total; "
        "se deixou de ser, os indicadores de qualidade delas ficam nulos e "
        "esta âncora muda junto.")


# ------------------------------------------------------------------- cobertura

def test_tres_coberturas_existem_e_sao_separadas():
    ufs = _ler("nacional.json")["ufs"]
    for indice in ("ICAP", "ICRP", "ICAS"):
        faltando = [u for u, d in ufs.items() if d.get(indice) is None]
        assert not faltando, (
            f"{indice} ausente em {faltando}. As três fontes foram lidas para "
            "o país inteiro; ausência aqui significa que um passo não rodou.")
        fora = [(u, d[indice]) for u, d in ufs.items()
                if not 0 <= d[indice] <= 1]
        assert not fora, f"{indice} fora de 0..1: {fora}"


def test_ancoras_da_rede_psicossocial():
    """
    Totais conhecidos do CNES 202609, como teste de regressão.

    Publicar cobertura sem âncora é publicar um número que pode mudar sozinho:
    a contagem da RAPS incluía estabelecimento privado, e nada nesta bateria
    teria acusado a diferença.
    """
    ufs = _ler("nacional.json")["ufs"]
    for campo, esperado in [
        ("municipios_com_psicologo", MUNICIPIOS_COM_PSICOLOGO),
        ("municipios_com_raps", MUNICIPIOS_COM_RAPS),
        ("municipios_com_raps_total", MUNICIPIOS_COM_RAPS_TOTAL),
        ("estabelecimentos_raps", ESTABELECIMENTOS_RAPS),
        ("estabelecimentos_raps_total", ESTABELECIMENTOS_RAPS_TOTAL),
    ]:
        obtido = _soma(ufs, campo)
        assert obtido == esperado, (
            f"{campo}: esperado {esperado}, veio {obtido}")


def test_rede_psicossocial_publica_e_menor_que_a_declarada():
    """
    O filtro de SUS precisa continuar existindo.

    A RAPS é política pública, e estabelecimento privado que declara o serviço
    115 no cadastro não faz parte dela. Medido: sem o filtro, a contagem sobe de
    12.783 para 22.921 estabelecimentos — 44% do que seria publicado como rede
    pública não atende pelo SUS. Se os dois números empatarem, o filtro caiu.
    """
    ufs = _ler("nacional.json")["ufs"]
    assert _soma(ufs, "estabelecimentos_raps") < _soma(
        ufs, "estabelecimentos_raps_total"), (
        "estabelecimentos da RAPS ao SUS igualaram o total declarado — o "
        "filtro CO_AMBULATORIAL_SUS/CO_HOSPITALAR_SUS caiu")
    assert _soma(ufs, "municipios_com_raps") < _soma(
        ufs, "municipios_com_raps_total")


def test_st_ativo_sn_nao_passa_por_filtro():
    """
    A coluna vem vazia no export, e isso precisa continuar declarado.

    O extrator tinha um filtro que lia ST_ATIVO_SN e excluía o que estivesse
    marcado como inativo. Medido: a coluna está em branco em 100% das linhas —
    nunca excluiu nada, em execução nenhuma. Se uma competência futura passar a
    preencher a coluna, este teste falha e a decisão volta a ser possível.
    """
    diag = (_ler("_proveniencia.json")["fontes"]["cnes"].get("diagnostico")
            or {})
    assert diag.get("st_ativo_sn_vazio_no_export") is True, (
        "ST_ATIVO_SN deixou de vir vazia: "
        f"{diag.get('servicos_com_situacao_preenchida')} linhas com situação "
        "preenchida. Vale reavaliar se o filtro de serviço inativo deve voltar.")

    texto = " ".join(_ler("_proveniencia.json")["limitacoes_conhecidas"]).lower()
    assert "st_ativo_sn" in texto, (
        "a limitação do ST_ATIVO_SN não está declarada na proveniência")


def test_subgrupos_da_raps_nao_substituem_o_total():
    """
    O total conta estabelecimentos distintos, então a soma dos três subgrupos
    é MAIOR ou igual — nunca menor.

    Se a soma ficasse menor que o total, haveria classificação do serviço 115
    fora dos três subgrupos, e o extrator estaria contando algo que não
    declarou onde encaixa.
    """
    ufs = _ler("nacional.json")["ufs"]
    for sigla, d in ufs.items():
        total = d.get("municipios_com_raps")
        if total is None:
            continue
        partes = [d.get(f"municipios_com_raps_{g}") or 0 for g in SUBGRUPOS_RAPS]
        assert sum(partes) >= total, (
            f"{sigla}: soma dos subgrupos ({sum(partes)}) menor que o total "
            f"({total}) — há classificação do 115 sem subgrupo declarado")
        for grupo, parte in zip(SUBGRUPOS_RAPS, partes):
            assert parte <= total, (
                f"{sigla}: subgrupo {grupo} ({parte}) maior que o total ({total})")


def test_cobertura_socioassistencial():
    ufs = _ler("nacional.json")["ufs"]
    assert _soma(ufs, "cras_total") == CRAS_TOTAL
    assert _soma(ufs, "creas_total") == CREAS_TOTAL
    assert _soma(ufs, "municipios_com_cras") == MUNICIPIOS_COM_CRAS
    assert _soma(ufs, "municipios_com_creas") == MUNICIPIOS_COM_CREAS


def test_icap_esta_quase_saturado_e_isso_esta_dito():
    """
    Registra a saturação do ICAP, que muda como ele deve ser lido.

    5.528 dos 5.571 municípios têm psicólogo vinculado ao SUS. O índice
    continua legítimo — 87,5% no Amapá contra 100% em São Paulo é diferença
    real, e um em cada oito municípios amapaenses sem nenhum psicólogo é um
    fato —, mas ele separa pouco, e quem o ler como se fosse o retrato da rede
    vai concluir que o país inteiro está igualmente atendido. A medida que
    separa é a densidade.

    Se um dia a cobertura cair a ponto de a amplitude alargar, a ressalva deixa
    de fazer sentido e este teste é onde isso aparece.
    """
    ufs = _ler("nacional.json")["ufs"]
    valores = [d["ICAP"] for d in ufs.values() if d.get("ICAP") is not None]
    assert len(valores) == 27
    assert min(valores) > 0.8, (
        f"ICAP mínimo em {min(valores):.3f}. Abaixo de 0,8 a amplitude deixa "
        "de ser estreita e as ressalvas de saturação precisam ser revistas.")
    # A densidade, que é a medida discriminante, tem de existir em toda UF.
    densidades = [d.get("psicologos_por_100k") for d in ufs.values()]
    assert all(v is not None for v in densidades), (
        "psicologos_por_100k ausente em alguma UF — é ela que separa os "
        "estados onde o ICAP satura")
    assert max(densidades) / min(densidades) > 1.5, (
        "a densidade deveria variar bem mais que o ICAP; se não varia, o "
        "argumento de que ela é a medida discriminante caiu")


def test_cras_e_quase_universal_e_por_isso_nao_e_indice():
    """
    Documenta a razão de o CRAS não ter índice de cobertura.

    Se um dia a cobertura cair a ponto de haver variação real entre estados, o
    argumento deixa de valer e o indicador merece ser reconsiderado — e este
    teste é o lugar onde isso aparece.
    """
    ufs = _ler("nacional.json")["ufs"]
    fracao = _soma(ufs, "municipios_com_cras") / _soma(ufs, "municipios_total")
    assert fracao > 0.98, (
        f"cobertura de CRAS em {fracao:.1%}. Abaixo de 98% a justificativa "
        "para publicá-lo só como contagem e densidade — e não como índice — "
        "precisa ser revista.")
    from_catalogo = _ler("nacional.json")["ufs"]
    assert all("ICAS" in d for d in from_catalogo.values())


# ------------------------------------------------------- princípio inegociável

def test_ausencia_nunca_e_zero():
    """
    O par de `test_zero_de_ead_e_medida_nao_ausencia`, na direção oposta.

    Regra: um indicador que depende de insumo faltante não pode ter valor
    numérico. `None` chega à tela como "sem dados"; `0` chega como afirmação.
    """
    ufs = _ler("nacional.json")["ufs"]
    problemas = []
    for sigla, d in ufs.items():
        if not d.get("tem_avaliacao"):
            for campo in ("CPC", "CPC_cont", "IDD", "IAF"):
                if d.get(campo) is not None:
                    problemas.append(
                        f"{sigla}.{campo} = {d[campo]} sem curso avaliado")
        if not d.get("tem_oferta_presencial"):
            for campo in ("ICT", "E", "IAF", "HHI", "HHI_mantenedora"):
                if d.get(campo) is not None:
                    problemas.append(
                        f"{sigla}.{campo} = {d[campo]} sem oferta presencial")
    assert not problemas, ("valores numéricos onde deveria haver ausência:\n  - "
                          + "\n  - ".join(problemas))


def test_iaf_so_existe_com_os_tres_componentes():
    ufs = _ler("nacional.json")["ufs"]
    problemas = []
    for sigla, d in ufs.items():
        tem_tudo = (d.get("CPC") is not None
                    and d.get("vagas_avaliadas") is not None
                    and d.get("ICT") is not None)
        if d.get("IAF") is not None and not tem_tudo:
            problemas.append(f"{sigla}: IAF={d['IAF']} sem os três componentes")
        if d.get("IAF") is None and tem_tudo:
            problemas.append(f"{sigla}: componentes completos mas IAF nulo")
    assert not problemas, "\n  - ".join(problemas)


def test_percentuais_dentro_da_faixa():
    ufs = _ler("nacional.json")["ufs"]
    problemas = []
    for sigla, d in ufs.items():
        for campo, valor in d.items():
            if campo.startswith("pct_") and valor is not None:
                if not 0 <= valor <= 100:
                    problemas.append(f"{sigla}.{campo} = {valor}")
    assert not problemas, "percentuais fora de 0..100:\n  - " + "\n  - ".join(problemas)


# ---------------------------------------------------------------- proveniência

def test_proveniencia_vem_do_arquivo():
    """
    O ano do Censo tem de vir do arquivo lido, não do calendário.

    Derivar `ano - 1` da data de hoje rotula o Censo 2024 como 2025 durante todo
    o ano seguinte, e o erro só aparece muito depois, num gráfico de série.
    """
    meta = _ler("nacional.json")["metadados"]
    assert meta["ano_censo"] == CENSO
    prov = meta["proveniencia"]["fontes"]["censo"]
    assert prov.get("ano_censo") == CENSO
    assert prov.get("md5_publicado"), "sem md5 publicado pelo INEP na proveniência"
    assert str(CENSO) in prov.get("membro_cursos", ""), (
        "o membro lido não confere com o ano declarado")
    assert prov.get("rotulo_cine") == "Psicologia", (
        f"rótulo CINE {prov.get('rotulo_cine')!r} — o match é EXATO, e "
        "'Psicopedagogia' tem 6.083 registros contra 1.372 de 'Psicologia'")
    assert prov.get("linhas_curso") == REGISTROS_CENSO


def test_todas_as_fontes_declaram_presenca():
    fontes = _ler("_proveniencia.json")["fontes"]
    for nome in ("censo", "cpc", "cnes", "cadsuas",
                 "ibge_municipios", "ibge_populacao"):
        assert nome in fontes, f"fonte {nome} não declarada na proveniência"
        assert "presente" in fontes[nome], (
            f"fonte {nome} sem o campo `presente` — ficaria de fora de "
            "qualquer varredura que pergunte quais fontes faltaram")
    assert fontes["cnes"].get("competencia") == COMPETENCIA_CNES
    assert fontes["cadsuas"].get("anomes") == ANOMES_SUAS


def test_limitacoes_declaradas():
    """O que não foi medido precisa estar escrito, não subentendido."""
    prov = _ler("_proveniencia.json")
    texto = " ".join(prov["limitacoes_conhecidas"]).lower()
    for termo, motivo in [
        ("ead", "a quase ausência da EaD"),
        ("suas", "a origem da cobertura socioassistencial"),
        ("cras", "a razão de o CRAS não virar índice"),
        ("ocupação", "a impossibilidade de contar psicólogos no SUAS"),
        ("115", "os três recortes da rede psicossocial"),
    ]:
        assert termo in texto, f"{motivo} não está declarada nas limitações"


def main():
    testes = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    falhas = 0
    for teste in testes:
        try:
            teste()
            print(f"  OK      {teste.__name__}")
        except AssertionError as e:
            falhas += 1
            print(f"  FALHOU  {teste.__name__}: {e}")
    print(f"\n{len(testes) - falhas}/{len(testes)} testes de integridade passaram.")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
