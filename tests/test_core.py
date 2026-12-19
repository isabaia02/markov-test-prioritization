"""Testes do pacote prioritization com a cadeia de 2 estados de conftest.TOY_YAML."""

import pytest

from fsm_model_io import load_fsm
from prioritization import (
    Heuristic,
    StationaryStateHeuristic,
    TestCase,
    TransitionProbabilityHeuristic,
    compute_stationary_distribution,
    prioritize,
    rank_descending,
    same_rank,
)
from prioritization.markov import build_state_list
from prioritization.metrics import Stopwatch
from suite_io import load_test_cases


def _cases(tmp_path, fsm, lines):
    suite = tmp_path / "suite.txt"
    suite.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return load_test_cases(str(suite), fsm)


# ---------- markov ----------

def test_stationary_distribution_matches_hand_calculation(toy_model_path):
    stationary = compute_stationary_distribution(load_fsm(toy_model_path))
    assert stationary.pi["A"] == pytest.approx(0.4)
    assert stationary.pi["B"] == pytest.approx(0.6)
    assert sum(stationary.pi.values()) == pytest.approx(1.0)
    assert stationary.warnings == [] and stationary.artificial_states == []


def test_state_without_exit_gets_artificial_transition_back_to_initial(write_yaml):
    path = write_yaml("""\
        states:
          - A
          - B
        initial_state: A
        final_states:
          - B
        transitions:
          - A,0,0,B,1.0
    """)
    fsm = load_fsm(path)
    assert build_state_list(fsm) == ["A", "B"]
    stationary = compute_stationary_distribution(fsm)
    assert stationary.pi["A"] == pytest.approx(0.5)
    assert stationary.pi["B"] == pytest.approx(0.5)
    assert stationary.artificial_states == ["B"]
    assert len(stationary.warnings) == 1 and "artificial" in stationary.warnings[0]


# ---------- heuristics ----------

def test_h1_is_product_of_transition_probabilities(toy_model_path):
    h1 = TransitionProbabilityHeuristic()
    h1.prepare(load_fsm(toy_model_path))
    # entrada "01": A -0-> A (t1, 0.25), A -1-> B (t2, 0.75)
    case = TestCase(id="c", input_sequence="01", transition_sequence=["t1", "t2"])
    assert h1.score(case) == pytest.approx(0.1875)


def test_h1_of_empty_path_is_one(toy_model_path):
    h1 = TransitionProbabilityHeuristic()
    h1.prepare(load_fsm(toy_model_path))
    assert h1.score(TestCase(id="c", input_sequence="")) == 1.0


def test_h2_is_product_of_stationary_probabilities_including_repeats(toy_model_path):
    h2 = StationaryStateHeuristic()
    h2.prepare(load_fsm(toy_model_path))
    # estados visitados por "01": A, A, B -> 0.4 * 0.4 * 0.6
    case = TestCase(id="c", input_sequence="01", state_sequence=["A", "A", "B"])
    assert h2.score(case) == pytest.approx(0.096)


def test_custom_heuristic_plugs_into_prioritize(toy_model_path, tmp_path):
    class PathLength(Heuristic):
        name = "len"

        def score(self, case):
            return len(case.transition_sequence)

    fsm = load_fsm(toy_model_path)
    result = prioritize(_cases(tmp_path, fsm, ["1", "011"]), fsm, [PathLength()])
    assert result.heuristic_names == ["len"]
    assert [r.ranks["len"] for r in result.cases] == [2, 1]


# ---------- ranking ----------

def test_rank_descending_with_ties_keeps_input_order():
    assert rank_descending([0.5, 0.9, 0.5]) == [2, 1, 3]
    assert rank_descending([1.0, 1.0, 1.0]) == [1, 2, 3]
    assert rank_descending([]) == []


# ---------- metrics ----------

def test_same_rank():
    assert same_rank(2, 2) is True
    assert same_rank(1, 2) is False


def test_stopwatch_accumulates():
    sw = Stopwatch()
    with sw:
        pass
    first = sw.elapsed
    with sw:
        pass
    assert 0 <= first <= sw.elapsed


# ---------- prioritizer ----------

def test_prioritize_ranks_in_descending_score(toy_model_path, tmp_path):
    fsm = load_fsm(toy_model_path)
    result = prioritize(_cases(tmp_path, fsm, ["01", "1", "11"]), fsm)

    assert result.heuristic_names == ["h1", "h2"]
    assert [r.scores["h1"] for r in result.cases] == pytest.approx([0.1875, 0.75, 0.375])
    assert [r.scores["h2"] for r in result.cases] == pytest.approx([0.096, 0.24, 0.144])
    assert [r.ranks["h1"] for r in result.cases] == [3, 1, 2]
    assert [r.ranks["h2"] for r in result.cases] == [3, 1, 2]
    assert result.times["h1"] >= 0 and result.times["h2"] >= 0


def test_ties_keep_original_suite_order(toy_model_path, tmp_path):
    fsm = load_fsm(toy_model_path)
    result = prioritize(_cases(tmp_path, fsm, ["1", "1", "1"]), fsm)
    assert [r.ranks["h1"] for r in result.cases] == [1, 2, 3]
    assert [r.ranks["h2"] for r in result.cases] == [1, 2, 3]
