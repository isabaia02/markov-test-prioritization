"""
suite_io.py - Leitura das suítes de teste do benchmark (arquivos
tshnina.txt, tshsi.txt, tsp3.txt, tsw.txt, tsspy.txt) e reconstrução do
caminho (sequência de transições e de estados) que cada caso de teste
percorre na MEF.

Formato dos arquivos: uma sequência de teste por linha, escrita como uma
string de dígitos sem separador (ex.: "1011"). Cada dígito é um SÍMBOLO
DE ENTRADA (ver fs/fz na definição formal de MEF) a ser aplicado, em
ordem, a partir do estado inicial.

PREMISSA: o README do benchmark não especifica o formato das linhas dessas
suítes. A leitura como "sequência de símbolos de entrada, um dígito por
símbolo" foi inferida e confirmada empiricamente: as sequências dos
arquivos de exemplo foram percorridas com sucesso nas MEFs, sem nenhum par
(estado, entrada) inválido. Ela pressupõe entradas de um único dígito (0-9);
MEFs com 10 ou mais símbolos de entrada exigiriam outro separador, e uma
sequência incompatível com a MEF gera erro em prioritization.paths.rebuild_path.

Este módulo só LÊ o arquivo; a travessia da MEF fica em prioritization.paths.

Métodos reconhecidos (identificador do método -> nome do arquivo no dataset):
    H   -> tshnina.txt
    HSI -> tshsi.txt
    P   -> tsp3.txt
    W   -> tsw.txt
    PY  -> tsspy.txt (suíte extra, fora da documentação do benchmark)
"""

from prioritization.model import TestCase
from prioritization.paths import build_input_index, rebuild_path

# Os nomes de arquivo são os do dataset (formato externo), por isso não são traduzidos.
SUITE_FILE_BY_METHOD = {
    "H": "tshnina.txt",
    "HSI": "tshsi.txt",
    "P": "tsp3.txt",
    "W": "tsw.txt",
    "PY": "tsspy.txt",
}


def load_suite(file_path):
    """Lê o arquivo e devolve a lista de sequências de entrada (uma string
    de dígitos por linha), na ordem em que aparecem. Linhas em branco são
    ignoradas."""
    with open(file_path, encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    return lines


def load_test_cases(suite_path, fsm, id_prefix="CT"):
    """Lê a suíte e devolve uma lista de TestCase, já com o caminho
    (transições/estados/saídas) reconstruído na MEF informada."""
    sequences = load_suite(suite_path)
    index = build_input_index(fsm)
    cases = []
    for idx, seq in enumerate(sequences, start=1):
        transitions, states, outputs = rebuild_path(seq, fsm, index)
        cases.append(TestCase(
            id=f"{id_prefix}{idx:03d}",
            input_sequence=seq,
            transition_sequence=transitions,
            state_sequence=states,
            output_sequence=outputs,
        ))
    return cases
