"""
prioritizer.py - Aplica uma lista de heurísticas a uma suíte de teste.

Entrada:  casos de teste (TestCase com caminho reconstruído), a FSM e as
          heurísticas (padrão: H1 e H2).
Saída:    PrioritizationResult com, para cada caso, a pontuação e a posição
          segundo cada heurística, e o tempo de cada heurística.

Tempo de uma heurística = prepare(fsm) + score() de todos os casos +
ranking. Para H2 isso inclui o cálculo de pi; para H1 o preparo é vazio.
"""

from dataclasses import dataclass, field

from .heuristics import default_heuristics
from .metrics import Stopwatch
from .ranking import rank_descending


@dataclass
class CaseResult:
    """Resultado de um caso. scores/ranks: nome da heurística -> valor."""

    case: object
    scores: dict = field(default_factory=dict)
    ranks: dict = field(default_factory=dict)


@dataclass
class PrioritizationResult:
    """cases: lista de CaseResult na ordem original da suíte.
    times: nome da heurística -> segundos.
    warnings: nome da heurística -> avisos do preparo.
    """

    cases: list
    heuristic_names: list
    times: dict
    warnings: dict


def prioritize(test_cases, fsm, heuristics=None):
    """Pontua e ordena os casos segundo cada heurística (ver docstring do módulo)."""
    heuristics = heuristics if heuristics is not None else default_heuristics()
    results = [CaseResult(case=c) for c in test_cases]
    times, warnings = {}, {}

    for h in heuristics:
        sw = Stopwatch()
        with sw:
            h.prepare(fsm)
            scores = [h.score(r.case) for r in results]
            ranks = rank_descending(scores)
        for r, s, k in zip(results, scores, ranks):
            r.scores[h.name] = s
            r.ranks[h.name] = k
        times[h.name] = sw.elapsed
        warnings[h.name] = list(h.warnings)

    return PrioritizationResult(
        cases=results,
        heuristic_names=[h.name for h in heuristics],
        times=times,
        warnings=warnings,
    )
