"""
paths.py - Reconstrução do caminho de um caso de teste na MEF.

Entrada:  sequência de símbolos de entrada (ex.: "1011") e a FSM.
Saída:    (transições percorridas, estados visitados, saídas produzidas).

A travessia começa em fsm.initial_state e aplica um símbolo por vez usando
a função de próximo estado definida por (origem, entrada) -> transição.
Ela vai até o fim da sequência, mesmo que passe por um estado final.
"""


def build_input_index(fsm):
    """Índice (origem, entrada) -> id da transição.

    Construir uma vez por MEF e reaproveitar em todos os casos da suíte.
    Transições sem símbolo de entrada (formato de 3 campos) ficam de fora.
    """
    index = {}
    for tid, t in fsm.transitions.items():
        if t["input"] is not None:
            index[(t["source"], t["input"])] = tid
    return index


def rebuild_path(input_sequence, fsm, index=None):
    """Percorre a MEF a partir do estado inicial.

    Devolve (transition_sequence, state_sequence, output_sequence).
    Lança ValueError se algum símbolo não tiver transição a partir do
    estado atual.
    """
    if index is None:
        index = build_input_index(fsm)

    state = fsm.initial_state
    states = [state]
    traversed_transitions = []
    outputs = []

    for symbol in input_sequence:
        key = (state, symbol)
        if key not in index:
            raise ValueError(
                f"Sequência '{input_sequence}': não existe transição para "
                f"(estado={state}, entrada={symbol}). Isso pode indicar que "
                f"a suíte não usa 1 dígito por símbolo de entrada, ou que o "
                f"arquivo da MEF não é compatível com esta suíte."
            )
        tid = index[key]
        t = fsm.transitions[tid]
        states.append(t["target"])
        traversed_transitions.append(tid)
        outputs.append(t["output"])
        state = t["target"]

    return traversed_transitions, states, outputs
