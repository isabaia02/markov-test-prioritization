# Heurísticas e métricas

Referência técnica do pacote `src/prioritization/`: o que cada componente recebe, o que devolve, como calcula e como trata empates. Nenhum desses módulos lê ou grava arquivos.

## Sumário

1. [Visão geral do fluxo](#1-visão-geral-do-fluxo)
2. [Notação](#2-notação)
3. [Reconstrução do caminho](#3-reconstrução-do-caminho-pathspy)
4. [Distribuição estacionária π](#4-distribuição-estacionária-π-markovpy)
5. [H1 — probabilidade das transições](#5-h1--probabilidade-das-transições)
6. [H2 — probabilidade estacionária dos estados](#6-h2--probabilidade-estacionária-dos-estados)
7. [Ranking e tratamento de empates](#7-ranking-e-tratamento-de-empates-rankingpy)
8. [Métricas](#8-métricas-metricspy)
9. [Como adicionar uma heurística](#9-como-adicionar-uma-heurística)
10. [Referências](#10-referências)

## 1. Visão geral do fluxo

```text
LEITURA (I/O)                 NÚCLEO (src/prioritization/, sem I/O)            GRAVAÇÃO (I/O)
fsm_model_io.load_fsm ──► FSM ─┐
suite_io.load_test_cases ──────┼─► paths.rebuild_path ─► TestCase[]
                               │                          │
                               └──────────────► prioritizer.prioritize
                                                  para cada heurística h:
                                                    h.prepare(fsm)          (ex.: π para H2)
                                                    h.score(caso)           (pontuação)
                                                    ranking.rank_descending (posições)
                                                    metrics.Stopwatch       (tempo)
                                                          │
                                                          ▼
                                               PrioritizationResult ──► results_io ─► CSV
```

| Módulo | Responsabilidade |
|---|---|
| `model.py` | Estruturas `FSM` e `TestCase`. |
| `paths.py` | Percorre a MEF com uma sequência de entrada. |
| `markov.py` | Matriz de transição P e distribuição estacionária π. |
| `heuristics.py` | Classe base `Heuristic` e as heurísticas H1 e H2. |
| `ranking.py` | Converte pontuações em posições, com a regra de desempate. |
| `metrics.py` | `same_rank` (concordância H1 × H2) e `Stopwatch` (tempo). |
| `prioritizer.py` | Aplica as heurísticas à suíte e junta os resultados. |

## 2. Notação

| Símbolo | Significado |
|---|---|
| S | conjunto de estados da MEF |
| s₀ | estado inicial (`initial_state`) |
| c | caso de teste com sequência de entrada x₁x₂…xₙ |
| t₁, …, tₙ | transições percorridas por c (`transition_sequence`) |
| s₀, s₁, …, sₙ | estados visitados por c, com s₀ e repetições (`state_sequence`) |
| p(t) | probabilidade da transição t (campo 5 de `transitions` no YAML) |
| P | matriz de transição \|S\| × \|S\| |
| π(s) | probabilidade estacionária do estado s |

## 3. Reconstrução do caminho (`paths.py`)

| | |
|---|---|
| **Entrada** | sequência de entrada (string, um caractere por símbolo) e a `FSM`. |
| **Saída** | `(transições, estados, saídas)`: listas de tamanho n, n + 1 e n. |
| **Regra** | a partir de s₀, para cada símbolo xₖ, segue a única transição com origem sₖ₋₁ e entrada xₖ. |
| **Erro** | `ValueError` se não existir transição para (estado atual, símbolo). |

A travessia vai até o fim da sequência, mesmo que passe por um estado de `final_states`.

## 4. Distribuição estacionária π (`markov.py`)

Usada só por H2.

| | |
|---|---|
| **Entrada** | `FSM`. |
| **Saída** | `StationaryDistribution`: `pi` (estado → probabilidade), `artificial_states` e `warnings`. |

**Matriz de transição.** Estados em ordem alfabética. Transições entre o mesmo par (com entradas diferentes) são somadas:

```text
P[i][j] = Σ p(t)   para toda transição t com origem i e destino j
```

**Sistema resolvido.** π é o vetor que satisfaz:

```text
π · P = π        Σₛ π(s) = 1        π(s) ≥ 0
```

Reescrito como (Pᵀ − I) · π = 0. Uma das equações é redundante, então a última linha é trocada pela normalização Σ π(s) = 1 e o sistema é resolvido com `numpy.linalg.solve` (método direto padrão para cadeias pequenas; Stewart, 1994).

**Estado sem saída.** Uma linha de P só com zeros recebe P[i][s₀] = 1 (volta ao estado inicial). A transição artificial existe só nessa matriz: não altera a `FSM` nem o H1. Gera um aviso.

**Premissa.** A cadeia (já com as transições artificiais) precisa ser irredutível para que π exista e seja única (Kemeny & Snell, 1960; Norris, 1997). Se não for, `numpy` pode lançar `LinAlgError` ou devolver um vetor sem significado. Esse caso não é tratado.

## 5. H1 — probabilidade das transições

Classe: `TransitionProbabilityHeuristic` (`name = "h1"`).

```text
H1(c) = p(t₁) · p(t₂) · … · p(tₙ)
```

| | |
|---|---|
| **Entrada** | `case.transition_sequence` e as probabilidades de `fsm.transitions`. |
| **Saída** | `float` em [0, 1]. Para n = 0, H1 = 1 (produto vazio). |
| **Pré-cálculo** | nenhum. |
| **Interpretação** | probabilidade de, partindo de s₀, o uso modelado pela cadeia percorrer exatamente esse caminho (modelo de uso por cadeia de Markov; Whittaker & Thomason, 1994). |

## 6. H2 — probabilidade estacionária dos estados

Classe: `StationaryStateHeuristic` (`name = "h2"`).

```text
H2(c) = π(s₀) · π(s₁) · … · π(sₙ)
```

| | |
|---|---|
| **Entrada** | `case.state_sequence` (n + 1 estados, inclui s₀ e repetições) e π. |
| **Saída** | `float` em [0, 1]. |
| **Pré-cálculo** | π, uma vez por `FSM`, em `prepare()`. |
| **Interpretação** | prioriza casos que passam por estados onde o sistema fica mais tempo a longo prazo. |

**Propriedades comuns a H1 e H2**

- Ambas multiplicam valores ≤ 1, logo **casos mais longos tendem a ter pontuação menor**.
- Em sequências muito longas o produto pode chegar a `0.0` por *underflow* (abaixo de ~10⁻³⁰⁸ em `float64`). Esses casos empatam em zero e caem na regra de desempate.
- A origem de H1 e H2 como heurísticas de priorização é a proposta do grupo de pesquisa. *(Incluir aqui a referência do artigo/projeto quando houver.)*

## 7. Ranking e tratamento de empates (`ranking.py`)

| | |
|---|---|
| **Entrada** | lista de pontuações, na ordem da suíte. |
| **Saída** | lista de posições alinhada com a entrada. |

**Regra**

1. Ordem **decrescente**: maior pontuação = posição 1.
2. Posições **únicas** de 1 a N (ranking ordinal): não existe "1, 1, 3".
3. **Empate** (pontuações exatamente iguais): vence quem aparece primeiro na suíte (menor `CT###`). Isso vem da estabilidade do `sorted()` do Python, garantida também com `reverse=True` (documentação do Python, *Sorting HOW TO*).

```text
pontuações  [0.5, 0.9, 0.5]
posições    [2,   1,   3  ]   ← os dois 0.5 mantêm a ordem da suíte
```

**O que conta como empate.** Igualdade exata de `float`, sem tolerância. Caminhos idênticos sempre empatam (mesmos fatores, mesma ordem). Caminhos diferentes cujo produto é matematicamente igual podem diferir no último dígito por arredondamento e, nesse caso, **não** são tratados como empate.

**H1 e H2 são ordenados de forma independente**, cada um com a mesma regra.

## 8. Métricas (`metrics.py`)

### `same_rank` — concordância H1 × H2

```text
same_rank(c) = (rank_h1(c) == rank_h2(c))
```

| | |
|---|---|
| **Entrada** | duas posições do mesmo caso. |
| **Saída** | `bool`. Coluna `same_rank` do CSV. |

Como as posições são únicas (seção 7), dois casos empatados nas duas heurísticas recebem a mesma posição nos dois rankings e contam como concordantes.

### `Stopwatch` — tempo de execução

| | |
|---|---|
| **Medição** | `time.perf_counter()`, em segundos. |
| **O que entra** | `prepare(fsm)` + `score()` de todos os casos + ranking. |
| **H1** (`h1_time_s`) | pontuações + ranking. |
| **H2** (`h2_time_s`) | cálculo de π + pontuações + ranking. |
| **O que não entra** | leitura de arquivos, reconstrução dos caminhos e gravação do CSV (só em `processing_time_s`). |

Os tempos dependem da máquina; pontuações e posições são determinísticas.

## 9. Como adicionar uma heurística

```python
from prioritization import Heuristic, default_heuristics, prioritize

class PathLength(Heuristic):
    name = "h3"                      # vira score_h3 / rank_h3 / h3_time_s no CSV
    description = "Comprimento do caminho"

    def prepare(self, fsm):          # opcional: pré-cálculo por FSM
        super().prepare(fsm)

    def score(self, case):           # maior = mais prioritário
        return len(case.transition_sequence)

result = prioritize(cases, fsm, default_heuristics() + [PathLength()])
```

`ranking`, `metrics` e `results_io` não precisam mudar. A coluna `same_rank` continua comparando as duas primeiras heurísticas da lista.

## 10. Referências

- KEMENY, J. G.; SNELL, J. L. *Finite Markov Chains*. Princeton: Van Nostrand, 1960. — existência e unicidade de π em cadeias irredutíveis.
- NORRIS, J. R. *Markov Chains*. Cambridge University Press, 1997. — distribuição estacionária, irredutibilidade.
- STEWART, W. J. *Introduction to the Numerical Solution of Markov Chains*. Princeton University Press, 1994. — resolução direta de (Pᵀ − I)π = 0 com a equação de normalização.
- WHITTAKER, J. A.; THOMASON, M. G. A Markov chain model for statistical software testing. *IEEE Transactions on Software Engineering*, v. 20, n. 10, p. 812–824, 1994. — modelo de uso por cadeia de Markov; probabilidade de um caminho como produto das probabilidades das transições.
- ROTHERMEL, G.; UNTCH, R. H.; CHU, C.; HARROLD, M. J. Prioritizing test cases for regression testing. *IEEE Transactions on Software Engineering*, v. 27, n. 10, p. 929–948, 2001. — definição do problema de priorização de casos de teste.
- PYTHON SOFTWARE FOUNDATION. *Sorting HOW TO* — estabilidade de `sorted()`. https://docs.python.org/3/howto/sorting.html
