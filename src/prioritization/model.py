"""
model.py - Estruturas de dados compartilhadas entre leitura e cálculo.

FSM       MEF probabilística (equivale a uma cadeia de Markov de tempo
          discreto com rótulos de entrada/saída nas transições).
TestCase  um caso de teste: sequência de entrada e o caminho que ela
          percorre na MEF.
"""

from dataclasses import dataclass, field


@dataclass
class FSM:
    """MEF probabilística.

    states         estados na ordem declarada no arquivo.
    initial_state  estado onde todo caso de teste começa.
    final_states   carregado, mas não interrompe a travessia (ver README).
    transitions    id -> {"source", "target", "probability", "input", "output"}.
                   Os ids são "t1", "t2", ... na ordem do arquivo.
                   "input"/"output" são None quando o arquivo não os informa.
    warnings       avisos de validação produzidos na leitura.
    """

    states: list
    initial_state: str
    final_states: set
    transitions: dict
    warnings: list = field(default_factory=list)


@dataclass
class TestCase:
    """Caso de teste com o caminho já reconstruído na MEF.

    id                   "CT001", "CT002", ... na ordem da suíte.
    input_sequence       símbolos de entrada (um caractere por símbolo).
    transition_sequence  ids das transições percorridas (tamanho n).
    state_sequence       estados visitados, incluindo o inicial (tamanho n + 1).
    output_sequence      saídas produzidas (tamanho n).
    """

    __test__ = False  # evita que o pytest tente coletar esta classe como teste

    id: str
    input_sequence: str
    transition_sequence: list = field(default_factory=list)
    state_sequence: list = field(default_factory=list)
    output_sequence: list = field(default_factory=list)
