"""
ranking.py - Posição de cada caso a partir das pontuações.

Regra:
    - ordem DECRESCENTE de pontuação (maior pontuação = posição 1);
    - posições únicas 1..N (ranking ordinal, sem posições repetidas);
    - EMPATE: casos com pontuação exatamente igual (comparação de float,
      sem tolerância) mantêm a ordem original da suíte. Isso é garantido
      pela estabilidade de sorted() do Python, que vale também com
      reverse=True.

Exemplo: pontuações [0.5, 0.9, 0.5] -> posições [2, 1, 3].
"""


def rank_descending(scores):
    """Recebe a lista de pontuações (na ordem da suíte) e devolve a lista
    de posições, alinhada com a entrada."""
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    ranks = [0] * len(scores)
    for position, i in enumerate(order, start=1):
        ranks[i] = position
    return ranks
