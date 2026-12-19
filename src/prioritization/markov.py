"""
markov.py - Matriz de transição e distribuição estacionária da MEF.

Matriz de transição P (n x n), estados em ordem alfabética:
    P[i][j] = soma das probabilidades das transições i -> j

Várias transições entre o mesmo par (entradas diferentes) são SOMADAS.

Distribuição estacionária pi: único vetor que satisfaz
    pi P = pi,   soma_i pi_i = 1,   pi_i >= 0

Resolução: o sistema (P^T - I) pi = 0 tem uma equação redundante; a última
é substituída por soma_i pi_i = 1 e o sistema linear é resolvido com
numpy.linalg.solve.

Estados sem saída: uma linha de P só com zeros (estado absorvente sem
transições declaradas) recebe P[i][inicial] = 1. Essa transição artificial
existe só nesta matriz; não altera a FSM nem H1.

Premissa: a cadeia (já com as transições artificiais) é irredutível. Se não
for, pi não é única: numpy pode lançar LinAlgError (matriz singular) ou
devolver uma solução sem significado. Esse caso não é tratado.
"""

from dataclasses import dataclass, field

import numpy as np


@dataclass
class StationaryDistribution:
    """pi: estado -> probabilidade estacionária.
    artificial_states: estados que receberam a transição artificial.
    warnings: mensagens para o usuário (uma, se houve transição artificial).
    """

    pi: dict
    artificial_states: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def build_state_list(fsm):
    """Estados declarados + estados citados nas transições, em ordem alfabética."""
    states = set(fsm.states)
    for t in fsm.transitions.values():
        states.add(t["source"])
        states.add(t["target"])
    return sorted(states)


def build_transition_matrix(fsm, states):
    """Devolve (P, index, states_without_exit).

    index: estado -> linha/coluna em P.
    states_without_exit: estados que receberam a transição artificial.
    """
    n = len(states)
    index = {state: i for i, state in enumerate(states)}
    P = np.zeros((n, n))

    for t in fsm.transitions.values():
        P[index[t["source"]]][index[t["target"]]] += t["probability"]

    states_without_exit = []
    for state in states:
        i = index[state]
        if P[i].sum() == 0:
            P[i][index[fsm.initial_state]] = 1.0
            states_without_exit.append(state)

    return P, index, states_without_exit


def compute_stationary_distribution(fsm):
    """Calcula pi para a FSM. Ver docstring do módulo."""
    states = build_state_list(fsm)
    P, _, states_without_exit = build_transition_matrix(fsm, states)

    n = len(states)
    A = P.T - np.eye(n)
    A[-1, :] = 1.0
    b = np.zeros(n)
    b[-1] = 1.0
    pi_vector = np.linalg.solve(A, b)

    warnings = []
    if states_without_exit:
        warnings.append(
            "Transição artificial adicionada (só para o cálculo de pi) dos "
            f"estados {states_without_exit} de volta a '{fsm.initial_state}', "
            "pois não possuem transição de saída declarada."
        )

    return StationaryDistribution(
        pi={state: pi_vector[i] for i, state in enumerate(states)},
        artificial_states=states_without_exit,
        warnings=warnings,
    )
