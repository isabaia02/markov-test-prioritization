"""
metrics.py - Métricas calculadas sobre os resultados das heurísticas.

same_rank   concordância caso a caso entre dois rankings.
Stopwatch   tempo de execução de cada heurística (preparo + pontuação +
            ranking), medido com time.perf_counter().
"""

import time


def same_rank(rank_a, rank_b):
    """True se o caso ocupa a mesma posição nos dois rankings."""
    return rank_a == rank_b


class Stopwatch:
    """Acumula tempo em segundos. Uso:

        sw = Stopwatch()
        with sw:
            ...
        sw.elapsed
    """

    def __init__(self):
        self.elapsed = 0.0
        self._start = None

    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.elapsed += time.perf_counter() - self._start
        self._start = None
        return False
