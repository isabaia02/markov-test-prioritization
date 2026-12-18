"""
results_io.py - Gravação dos resultados de priorização em CSV.

Entrada:  um PrioritizationResult (prioritization.prioritizer) e os
          metadados do par modelo/suíte.
Saída:    um CSV com uma linha por caso de teste (colunas: CSV_FIELDS).

Só formata e grava: nenhum cálculo de heurística é feito aqui. O
arredondamento é apenas de exibição; os valores em memória e a ordenação
usam precisão completa.
"""

import csv
import os

from prioritization.metrics import same_rank


def csv_fields(heuristic_names):
    """Colunas do CSV para as heurísticas dadas (na ordem dada)."""
    return (
        ["model_file", "suite_method", "suite_file", "processing_time_s"]
        + [f"{h}_time_s" for h in heuristic_names]
        + ["id", "input_sequence", "transition_sequence", "state_sequence"]
        + [col for h in heuristic_names for col in (f"score_{h}", f"rank_{h}")]
        + ["same_rank"]
    )


CSV_FIELDS = csv_fields(["h1", "h2"])


def format_decimal(value):
    """Duas casas decimais."""
    return f"{value:.2f}"


def format_time(value):
    """Segundos com 9 casas (nanossegundos), para não virarem 0.00."""
    return f"{value:.9f}"


def format_score(value):
    """Duas casas; notação científica se o valor não nulo viraria 0.00."""
    if value != 0 and round(float(value), 2) == 0:
        return f"{value:.2e}"
    return format_decimal(value)


def build_rows(result, model_file, method, suite_file, processing_time_s):
    """Converte o PrioritizationResult em linhas (dicts) do CSV.

    same_rank compara as duas primeiras heurísticas (H1 x H2).
    """
    names = result.heuristic_names
    fixed = {
        "model_file": model_file,
        "suite_method": method,
        "suite_file": suite_file,
        "processing_time_s": format_time(processing_time_s),
    }
    for h in names:
        fixed[f"{h}_time_s"] = format_time(result.times[h])

    rows = []
    for r in result.cases:
        row = dict(fixed)
        row.update({
            "id": r.case.id,
            "input_sequence": r.case.input_sequence,
            "transition_sequence": "-".join(r.case.transition_sequence),
            "state_sequence": "-".join(r.case.state_sequence),
        })
        for h in names:
            row[f"score_{h}"] = format_score(r.scores[h])
            row[f"rank_{h}"] = r.ranks[h]
        row["same_rank"] = same_rank(r.ranks[names[0]], r.ranks[names[1]])
        rows.append(row)
    return rows


def write_csv(rows, fields, path):
    """Grava de forma atômica: escreve em <path>.tmp e renomeia. Uma execução
    interrompida não deixa CSV truncado (que seria pulado como "já existe")."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp_path, path)
