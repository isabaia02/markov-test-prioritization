"""
heuristics.py - Heurísticas de priorização como classes.

Toda heurística segue o mesmo ciclo:
    1. prepare(fsm)  pré-cálculo que depende só do modelo (feito 1x por FSM);
    2. score(case)   pontuação de um caso de teste; maior = mais prioritário.

Para criar uma heurística nova, herde de Heuristic, defina `name` (usado nos
nomes das colunas do CSV, ex.: "h3" -> score_h3/rank_h3) e implemente score().
Ela passa a ser aceita por prioritizer.prioritize() sem outras mudanças no
núcleo.

Fórmulas e referências: docs/heuristicas-e-metricas.md.
"""

from abc import ABC, abstractmethod

from .markov import compute_stationary_distribution


class Heuristic(ABC):
    """Interface comum das heurísticas."""

    name = ""
    description = ""

    def __init__(self):
        self.fsm = None
        self.warnings = []

    def prepare(self, fsm):
        """Guarda a FSM e faz o pré-cálculo necessário. Chamar antes de score()."""
        self.fsm = fsm
        self.warnings = []

    @abstractmethod
    def score(self, case):
        """Pontuação do caso (TestCase com caminho reconstruído)."""


class TransitionProbabilityHeuristic(Heuristic):
    """H1 - produto das probabilidades das transições percorridas.

        H1(c) = prod_{k=1..n} p(t_k)

    Entrada: case.transition_sequence = [t_1, ..., t_n].
    Saída:   probabilidade do caminho em [0, 1]; 1.0 para n = 0.
    Pré-cálculo: nenhum.
    """

    name = "h1"
    description = "Produto das probabilidades das transições percorridas"

    def score(self, case):
        transitions = self.fsm.transitions
        value = 1.0
        for tid in case.transition_sequence:
            value *= transitions[tid]["probability"]
        return value


class StationaryStateHeuristic(Heuristic):
    """H2 - produto das probabilidades estacionárias dos estados visitados.

        H2(c) = prod_{k=0..n} pi(s_k)

    Entrada: case.state_sequence = [s_0, ..., s_n], com s_0 = estado inicial
             e repetições incluídas.
    Saída:   valor em [0, 1].
    Pré-cálculo: distribuição estacionária pi (markov.py), 1x por FSM.
    """

    name = "h2"
    description = "Produto das probabilidades estacionárias dos estados visitados"

    def __init__(self):
        super().__init__()
        self.pi = None

    def prepare(self, fsm):
        super().prepare(fsm)
        stationary = compute_stationary_distribution(fsm)
        self.pi = stationary.pi
        self.warnings = stationary.warnings

    def score(self, case):
        pi = self.pi
        value = 1.0
        for state in case.state_sequence:
            value *= pi[state]
        return value


def default_heuristics():
    """Novas instâncias de H1 e H2, na ordem usada nas saídas."""
    return [TransitionProbabilityHeuristic(), StationaryStateHeuristic()]

