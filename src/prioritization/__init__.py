"""
prioritization - núcleo de priorização de casos de teste com cadeias de Markov.

Nenhum módulo deste pacote lê ou grava arquivos: todos recebem objetos em
memória (FSM, TestCase) e devolvem objetos em memória. A leitura das
entradas fica em fsm_model_io.py, plain_fsm_io.py e suite_io.py; a gravação
das saídas, em results_io.py.

Módulos:
    model       estruturas de dados: FSM e TestCase
    paths       reconstrução do caminho de um caso de teste na MEF
    markov      matriz de transição e distribuição estacionária (pi)
    heuristics  heurísticas de pontuação (H1, H2) como classes
    ranking     ordenação por pontuação e regra de desempate
    metrics     métricas sobre os rankings e medição de tempo
    prioritizer aplica uma lista de heurísticas a uma suíte

Fórmulas, referências e regra de desempate: docs/heuristicas-e-metricas.md.
"""

from .heuristics import (
    Heuristic,
    StationaryStateHeuristic,
    TransitionProbabilityHeuristic,
    default_heuristics,
)
from .markov import StationaryDistribution, compute_stationary_distribution
from .metrics import same_rank
from .model import FSM, TestCase
from .paths import build_input_index, rebuild_path
from .prioritizer import CaseResult, PrioritizationResult, prioritize
from .ranking import rank_descending

__all__ = [
    "FSM",
    "TestCase",
    "Heuristic",
    "TransitionProbabilityHeuristic",
    "StationaryStateHeuristic",
    "default_heuristics",
    "StationaryDistribution",
    "compute_stationary_distribution",
    "rank_descending",
    "same_rank",
    "build_input_index",
    "rebuild_path",
    "CaseResult",
    "PrioritizationResult",
    "prioritize",
]
