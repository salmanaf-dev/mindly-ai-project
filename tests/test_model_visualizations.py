import csv
import json
import struct

import pytest
from PIL import Image

from ai.ml.visualize_experiments import (
    OUTPUT_NAMES,
    VisualizationInputError,
    generate_visualizations,
)


@pytest.fixture
def experiment_fixture(tmp_path):
    experiment_dir = tmp_path / "experiments"
    experiment_dir.mkdir()

    def write_csv(name, fields, rows):
        with (experiment_dir / name).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    cv_fields = ["model", "cv_macro_f1_mean", "cv_macro_f1_std", "cv_recall_tinggi_mean", "cv_recall_tinggi_std"]
    for fold in range(1, 6):
        cv_fields.extend((f"fold_{fold}_macro_f1", f"fold_{fold}_recall_tinggi"))
    cv_rows = []
    for index, model in enumerate(("Baseline", "LogReg", "RandomForest", "MLP")):
        row = {
            "model": model,
            "cv_macro_f1_mean": 0.60 + index * 0.02,
            "cv_macro_f1_std": 0.03,
            "cv_recall_tinggi_mean": 0.55 + index * 0.03,
            "cv_recall_tinggi_std": 0.04,
        }
        for fold in range(1, 6):
            row[f"fold_{fold}_macro_f1"] = 0.58 + index * 0.02 + fold * 0.002
            row[f"fold_{fold}_recall_tinggi"] = 0.50 + index * 0.03 + fold * 0.01
        cv_rows.append(row)
    write_csv("hasil_cv.csv", cv_fields, cv_rows)

    strategies = (
        "LogReg_initial",
        "class_weight_none",
        "class_weight_high_2",
        "grid_search_C",
    )
    write_csv(
        "hasil_perbaikan.csv",
        ["strategy", "cv_macro_f1_mean", "cv_macro_f1_std", "cv_recall_tinggi_mean", "cv_recall_tinggi_std"],
        [
            {
                "strategy": strategy,
                "cv_macro_f1_mean": 0.69 + index * 0.005,
                "cv_macro_f1_std": 0.04,
                "cv_recall_tinggi_mean": 0.70 + index * 0.02,
                "cv_recall_tinggi_std": 0.05,
            }
            for index, strategy in enumerate(strategies)
        ],
    )

    threshold_rows = []
    for threshold in (1.0, 0.4, 0.35):
        fold_metrics = [
            {"fold": fold, "macro_f1": 0.65 + fold * 0.01, "recall_tinggi": 0.70 + fold * 0.02}
            for fold in range(1, 6)
        ]
        threshold_rows.append(
            {
                "threshold": threshold,
                "macro_f1": 0.68,
                "recall_tinggi": 0.80,
                "precision_tinggi": 0.60,
                "per_fold": json.dumps(fold_metrics),
            }
        )
    write_csv(
        "hasil_threshold_comparison.csv",
        ["threshold", "macro_f1", "recall_tinggi", "precision_tinggi", "per_fold"],
        threshold_rows,
    )

    matrix = [[8, 1, 0], [2, 6, 2], [0, 1, 5]]
    class_report = {
        "rendah": {"precision": 0.8, "recall": 0.888, "f1-score": 0.842},
        "sedang": {"precision": 0.75, "recall": 0.6, "f1-score": 0.667},
        "tinggi": {"precision": 0.714, "recall": 0.833, "f1-score": 0.769},
    }
    (experiment_dir / "hasil_evaluasi_final.json").write_text(
        json.dumps(
            {
                "metrics": {
                    "n_samples": 25,
                    "class_order": ["rendah", "sedang", "tinggi"],
                    "confusion_matrix": matrix,
                    "classification_report": class_report,
                }
            }
        ),
        encoding="utf-8",
    )

    directions = [
        (actual, predicted)
        for actual in ("rendah", "sedang", "tinggi")
        for predicted in ("rendah", "sedang", "tinggi")
        if actual != predicted
    ]
    write_csv(
        "hasil_analisis_error_pairs_me07.csv",
        ["actual", "predicted", "training_oof_count", "holdout_aggregate_count"],
        [
            {
                "actual": actual,
                "predicted": predicted,
                "training_oof_count": 2,
                "holdout_aggregate_count": 1,
            }
            for actual, predicted in directions
        ],
    )

    profile_rows = []
    for group, n, shift in (("high_correct", 12, 0.0), ("high_to_medium", 5, 0.5)):
        for index, feature in enumerate(
            ("semester", "beban_sks", "jam_tidur", "jam_kerja", "jam_layar", "olahraga_per_minggu", "dukungan_sosial", "ipk")
        ):
            median = 2.0 + index + shift
            profile_rows.append(
                {
                    "data_scope": "ME-04 nested training OOF",
                    "group": group,
                    "n": n,
                    "feature": feature,
                    "status": "available",
                    "median": median,
                    "q25": median - 0.5,
                    "q75": median + 0.5,
                }
            )
    write_csv(
        "hasil_analisis_error_profiles_me07.csv",
        ["data_scope", "group", "n", "feature", "status", "median", "q25", "q75"],
        profile_rows,
    )

    (experiment_dir / "hasil_analisis_error_me07.json").write_text(
        json.dumps(
            {
                "training_oof": {
                    "n_samples": 640,
                    "analysis": {
                        "directed_errors": [
                            {"actual": actual, "predicted": predicted, "count": 2}
                            for actual, predicted in directions
                        ]
                    },
                },
                "me06_holdout_aggregate_only": {
                    "n_samples": 160,
                    "directed_error_pairs": [
                        {
                            "actual": actual,
                            "predicted": predicted,
                            "training_oof_count": 2,
                            "holdout_aggregate_count": 1,
                        }
                        for actual, predicted in directions
                    ],
                },
            }
        ),
        encoding="utf-8",
    )
    return experiment_dir


def test_generates_all_figures_in_requested_directory(experiment_fixture, tmp_path):
    output_dir = tmp_path / "figures"
    source_snapshots = {
        path.name: path.read_bytes() for path in experiment_fixture.iterdir() if path.is_file()
    }
    generated = generate_visualizations(experiment_fixture, output_dir)

    assert [path.name for path in generated] == list(OUTPUT_NAMES)
    assert all(path.parent == output_dir and path.is_file() for path in generated)
    for path in generated:
        content = path.read_bytes()
        assert content.startswith(b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", content[16:24])
        assert width >= 900 and height >= 600
        with Image.open(path) as image:
            assert image.info["dpi"][0] >= 299
    assert source_snapshots == {
        path.name: path.read_bytes() for path in experiment_fixture.iterdir() if path.is_file()
    }


def test_missing_experiment_file_has_clear_error_and_no_output(experiment_fixture, tmp_path):
    (experiment_fixture / "hasil_cv.csv").unlink()
    output_dir = tmp_path / "not-created"

    with pytest.raises(VisualizationInputError, match="hasil_cv.csv"):
        generate_visualizations(experiment_fixture, output_dir)

    assert not output_dir.exists()


def test_final_confusion_matrix_must_reconcile_with_sample_count(experiment_fixture, tmp_path):
    path = experiment_fixture / "hasil_evaluasi_final.json"
    result = json.loads(path.read_text(encoding="utf-8"))
    result["metrics"]["n_samples"] = 24
    path.write_text(json.dumps(result), encoding="utf-8")
    output_dir = tmp_path / "not-created"

    with pytest.raises(VisualizationInputError, match="n_samples"):
        generate_visualizations(experiment_fixture, output_dir)

    assert not output_dir.exists()
