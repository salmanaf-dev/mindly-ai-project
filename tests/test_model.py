import json
from pathlib import Path

import pytest
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyClassifier
import pandas as pd

from ai.ml.improve import (
    generate_threshold_oof,
    grid_search,
    select_high_risk_threshold,
)
from ai.ml.models import export_model, candidate_models
from ai.ml.predict import ModelUnavailable, load_model
from ai.ml.train import (
    compare_models,
    cv_strategy,
    train_selected,
    training_data_fingerprint,
)
from shared.features import CLASS_LABELS, FEATURE_NAMES
from app.services.screening import predict_screening
from ai.ml.evaluate import analyze_errors, analyze_saved_oof_errors


def test_probability_mapping_and_threshold(app, payload, model_artifact):
    payload.pop("consent")
    with app.app_context():
        result = predict_screening(payload)
    assert result["probabilities"] == {"sedang": 0.6, "tinggi": 0.25, "rendah": 0.15}
    assert result["category"] == "tinggi"
    assert result["model_version"] == "test-only-v1"


@pytest.mark.parametrize("threshold,expected", [(0.25, "tinggi"), (0.251, "sedang")])
def test_exact_threshold_and_argmax(app, payload, model_artifact, threshold, expected):
    model_artifact["high_risk_threshold"] = threshold
    (app.config["MODEL_DIR"] / "metadata.json").write_text(json.dumps(model_artifact))
    payload.pop("consent")
    with app.app_context():
        assert predict_screening(payload)["category"] == expected


@pytest.mark.parametrize(
    "field,value",
    [
        ("feature_names", ["ipk"]),
        ("class_labels", ["tinggi", "sedang", "rendah"]),
        ("sklearn_version", "wrong-version"),
        ("high_risk_threshold", -0.1),
        ("high_risk_threshold", True),
        ("model_version", ""),
    ],
)
def test_incompatible_metadata(app, payload, model_artifact, field, value):
    model_artifact[field] = value
    (app.config["MODEL_DIR"] / "metadata.json").write_text(json.dumps(model_artifact))
    payload.pop("consent")
    with app.app_context(), pytest.raises(ModelUnavailable):
        predict_screening(payload)


def test_model_loaded_once_per_process(app, payload, model_artifact, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from time import sleep

    import ai.ml.predict as inference
    from app import create_app

    original = inference.joblib.load
    calls = []

    def tracked_load(path):
        calls.append(path)
        sleep(0.02)  # Force overlap so concurrent first loads exercise cache synchronization.
        return original(path)

    monkeypatch.setattr(inference.joblib, "load", tracked_load)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(inference.load_model, [app.config["MODEL_DIR"]] * 4))
    restarted = create_app(dict(app.config))
    create_app(dict(app.config))
    payload.pop("consent")
    with restarted.app_context():
        assert predict_screening(payload)["category"] == "tinggi"
        assert predict_screening(payload)["category"] == "tinggi"
    assert len(calls) == 1


def test_model_factories_and_cv():
    models = candidate_models()
    assert set(models) == {"Baseline", "LogReg", "RandomForest", "MLP"}
    assert models["Baseline"].strategy == "most_frequent"
    for name in ("LogReg", "MLP"):
        assert isinstance(models[name], Pipeline)
        assert "standardscaler" in models[name].named_steps
    assert cv_strategy().n_splits == 5
    assert cv_strategy().random_state == 42
    search = grid_search(models["LogReg"], {"logisticregression__C": [0.1, 1]})
    assert search.scoring == "f1_macro"


def _small_training_frame(samples_per_class=5):
    rows = []
    labels = []
    for label_index, label in enumerate(CLASS_LABELS):
        for offset in range(samples_per_class):
            rows.append({name: float(label_index + offset / 10) for name in FEATURE_NAMES})
            labels.append(label)
    return pd.DataFrame(rows, columns=FEATURE_NAMES), pd.Series(labels)


def test_train_selected_fits_only_supplied_training_rows():
    x_train, y_train = _small_training_frame()
    model = train_selected(DummyClassifier(strategy="most_frequent"), x_train, y_train)
    assert model.n_features_in_ == len(FEATURE_NAMES)
    assert model.n_classes_ == len(CLASS_LABELS)


def test_threshold_selection_maps_classes_and_uses_inference_rule():
    # Columns are deliberately ordered differently from the confusion matrix contract.
    y_true = ["tinggi", "rendah", "sedang"] * 2
    probabilities = pd.DataFrame(
        [[0.7, 0.1, 0.2], [0.1, 0.8, 0.1], [0.1, 0.1, 0.8]] * 2,
        columns=["tinggi", "rendah", "sedang"],
    )
    result = select_high_risk_threshold(
        y_true, probabilities, ["tinggi", "rendah", "sedang"], [1, 1, 1, 2, 2, 2]
    )
    baseline = next(row for row in result["rows"] if row["threshold"] == 1.0)
    assert baseline["confusion_matrix"] == [[2, 0, 0], [0, 2, 0], [0, 0, 2]]
    assert baseline["macro_f1"] == 1.0
    assert baseline["predicted_tinggi"] == 2
    assert len(baseline["per_fold"]) == 2


def test_nested_threshold_oof_has_one_prediction_per_training_row():
    x_train, y_train = _small_training_frame(samples_per_class=10)
    oof = generate_threshold_oof(x_train, y_train)
    assert len(oof) == len(x_train)
    assert oof["source_row_index"].tolist() == x_train.index.tolist()
    assert not oof["source_row_index"].duplicated().any()
    assert oof["outer_fold"].value_counts().sort_index().to_dict() == {
        1: 6, 2: 6, 3: 6, 4: 6, 5: 6
    }
    assert oof[["p_rendah", "p_sedang", "p_tinggi"]].notna().all().all()
    assert (oof[["p_rendah", "p_sedang", "p_tinggi"]].sum(axis=1) - 1).abs().max() < 1e-6


def _fitted_logreg_for_export(samples_per_class=5):
    x_train, y_train = _small_training_frame(samples_per_class=samples_per_class)
    model = candidate_models()["LogReg"].fit(x_train, y_train)
    return model


def _export_metadata(model, training_rows=15):
    import sklearn

    return {
        "model_name": "Logistic Regression",
        "model_version": "test-candidate-v1",
        "training_dataset_type": "synthetic test fixture",
        "experiment_reference": "test-only",
        "feature_names": list(FEATURE_NAMES),
        "class_labels": list(model.classes_),
        "high_risk_threshold": 1.0,
        "sklearn_version": sklearn.__version__,
        "training_data_sha256": "a" * 64,
        "training_rows": training_rows,
        "training_seed": 42,
        "split_random_state": 42,
        "model_config": {},
        "preprocessing": [{"step": "standardscaler", "class": "StandardScaler"}],
    }


def test_export_model_reload_parity_and_predictor_compatibility(tmp_path):
    model = _fitted_logreg_for_export()
    artifact_dir = tmp_path / "artifact"
    exported = export_model(model, _export_metadata(model), artifact_dir)

    assert exported["metadata"]["export_verification"]["status"] == "passed"
    assert exported["metadata"]["export_verification"]["max_probability_abs_difference"] == 0
    assert (artifact_dir / "model.joblib").is_file()
    assert (artifact_dir / "metadata.json").is_file()
    loaded, metadata = load_model(artifact_dir)
    assert metadata["feature_names"] == list(FEATURE_NAMES)
    assert metadata["class_labels"] == list(loaded.classes_) == list(CLASS_LABELS)
    assert metadata["high_risk_threshold"] == 1.0
    assert metadata["model_sha256"]
    assert isinstance(loaded, Pipeline)
    assert "standardscaler" in loaded.named_steps

    payload = dict(zip(FEATURE_NAMES, [4, 18, 7.0, 0, 5.0, 3, 3, 3.2], strict=True))
    from ai.ml.predict import predict_screening as predict_from_export

    result = predict_from_export(payload, artifact_dir=artifact_dir)
    assert set(result["probabilities"]) == set(CLASS_LABELS)
    assert result["model_version"] == "test-candidate-v1"


def test_export_failure_before_publication_preserves_previous_bundle(tmp_path, monkeypatch):
    import ai.ml.models as model_module

    artifact_dir = tmp_path / "artifact"
    first_model = _fitted_logreg_for_export()
    export_model(first_model, _export_metadata(first_model), artifact_dir)
    old_model = (artifact_dir / "model.joblib").read_bytes()
    old_metadata = (artifact_dir / "metadata.json").read_bytes()

    second_model = _fitted_logreg_for_export()
    original_write_json = model_module._write_json

    def fail_metadata_write(path, data):
        if path.name == "metadata.json":
            raise OSError("simulated metadata write failure")
        return original_write_json(path, data)

    monkeypatch.setattr(model_module, "_write_json", fail_metadata_write)
    with pytest.raises(OSError, match="simulated metadata write failure"):
        export_model(second_model, _export_metadata(second_model), artifact_dir)

    assert (artifact_dir / "model.joblib").read_bytes() == old_model
    assert (artifact_dir / "metadata.json").read_bytes() == old_metadata
    assert load_model(artifact_dir)[1]["model_version"] == "test-candidate-v1"
    assert not list(tmp_path.glob(".model-export-stage-*"))


def test_export_rejects_metadata_class_order_mismatch(tmp_path):
    model = _fitted_logreg_for_export()
    metadata = _export_metadata(model)
    metadata["class_labels"] = list(reversed(metadata["class_labels"]))
    with pytest.raises(ValueError, match="Urutan kelas metadata"):
        export_model(model, metadata, tmp_path / "artifact")
    assert not (tmp_path / "artifact" / "model.joblib").exists()


def test_loader_rejects_model_checksum_mismatch(tmp_path):
    artifact_dir = tmp_path / "artifact"
    model = _fitted_logreg_for_export()
    export_model(model, _export_metadata(model), artifact_dir)
    with (artifact_dir / "model.joblib").open("ab") as stream:
        stream.write(b"tampered")
    with pytest.raises(ModelUnavailable):
        load_model(artifact_dir)


def test_export_publish_failure_restores_previous_bundle(tmp_path, monkeypatch):
    import ai.ml.models as model_module

    artifact_dir = tmp_path / "artifact"
    first_model = _fitted_logreg_for_export()
    export_model(first_model, _export_metadata(first_model), artifact_dir)
    old_model = (artifact_dir / "model.joblib").read_bytes()
    old_metadata = (artifact_dir / "metadata.json").read_bytes()
    second_model = _fitted_logreg_for_export()
    original_replace = model_module.os.replace
    failed = False

    def fail_stage_promotion(source, destination):
        nonlocal failed
        if (
            not failed
            and Path(source).name.startswith(".model-export-stage-")
            and Path(destination) == artifact_dir.resolve()
        ):
            failed = True
            raise OSError("simulated publish failure")
        return original_replace(source, destination)

    monkeypatch.setattr(model_module.os, "replace", fail_stage_promotion)
    with pytest.raises(OSError, match="simulated publish failure"):
        export_model(second_model, _export_metadata(second_model), artifact_dir)

    assert failed
    assert (artifact_dir / "model.joblib").read_bytes() == old_model
    assert (artifact_dir / "metadata.json").read_bytes() == old_metadata
    assert load_model(artifact_dir)[1]["model_version"] == "test-candidate-v1"
    assert not list(tmp_path.glob(".model-export-stage-*"))
    assert not list(tmp_path.glob(".model-export-backup-*"))


def test_export_training_reader_skips_nontraining_rows(tmp_path):
    from ai.ml.models import _read_training_rows_at_indices

    x_train, y_train = _small_training_frame()
    frame = x_train.copy()
    frame["risiko_stres"] = y_train
    holdout = {name: "HOLDOUT_MUST_NOT_PARSE" for name in FEATURE_NAMES}
    holdout["risiko_stres"] = "HOLDOUT_MUST_NOT_PARSE"
    frame = pd.concat([frame, pd.DataFrame([holdout])], ignore_index=True)
    csv_path = tmp_path / "synthetic.csv"
    frame.to_csv(csv_path, index=False)

    selected_x, selected_y = _read_training_rows_at_indices(csv_path, list(range(15)))
    pd.testing.assert_frame_equal(selected_x, x_train)
    assert selected_y.tolist() == y_train.tolist()


def test_model_card_states_frozen_candidate_and_actual_me06_results():
    from pathlib import Path

    card = Path("reports/model/model_card.md").read_text(encoding="utf-8").lower()
    assert "dievaluasi **satu kali**" in card
    assert "bukan alat diagnosis" in card
    assert "threshold `0,35`" in card
    assert "belum mencapai target `0,80`" in card


def test_evaluate_multiclass_reports_final_metrics_in_contract_order():
    from ai.ml.evaluate import evaluate_multiclass

    y_true = ["rendah", "rendah", "sedang", "sedang", "tinggi", "tinggi"]
    y_pred = ["rendah", "tinggi", "sedang", "tinggi", "rendah", "sedang"]
    probabilities = [[0.6, 0.3, 0.1]] * len(y_true)
    result = evaluate_multiclass(y_true, y_pred, probabilities, CLASS_LABELS)

    assert result["n_samples"] == 6
    assert result["class_order"] == ["rendah", "sedang", "tinggi"]
    assert result["confusion_matrix"] == [[1, 0, 1], [0, 1, 1], [1, 1, 0]]
    assert result["tinggi_as_rendah"] == 1
    assert result["tinggi_as_sedang"] == 1
    assert result["per_class"]["tinggi"]["support"] == 2
    assert result["classification_report"]["macro avg"]["f1-score"] == result["macro_f1"]


def test_final_holdout_reader_skips_nonselected_rows(tmp_path):
    from ai.ml.evaluate import _read_rows_at_indices

    x_train, y_train = _small_training_frame()
    frame = x_train.copy()
    frame["risiko_stres"] = y_train
    skipped = {name: "ROW_MUST_NOT_PARSE" for name in FEATURE_NAMES}
    skipped["risiko_stres"] = "ROW_MUST_NOT_PARSE"
    frame = pd.concat([frame, pd.DataFrame([skipped, skipped])], ignore_index=True)
    csv_path = tmp_path / "partition.csv"
    frame.to_csv(csv_path, index=False)

    selected = _read_rows_at_indices(csv_path, list(range(15)), dataset_rows=17)
    assert selected[list(FEATURE_NAMES)].equals(x_train)
    assert selected["risiko_stres"].tolist() == y_train.tolist()


def test_final_evaluation_refuses_second_run_before_reading_data(tmp_path):
    from ai.ml.evaluate import run_final_evaluation

    dataset_path = tmp_path / "not_parsed.csv"
    dataset_path.write_text("this file must not be parsed", encoding="utf-8")
    run_path = tmp_path / "already_started.json"
    run_path.write_text("{}", encoding="utf-8")
    with pytest.raises(FileExistsError, match="tidak boleh diulang"):
        run_final_evaluation(
            dataset_path=dataset_path,
            report_path=tmp_path / "report.json",
            run_path=run_path,
        )


def test_me06_started_marker_is_exclusive(tmp_path):
    from ai.ml.evaluate import _write_json_atomic

    marker = tmp_path / "started.json"
    _write_json_atomic(marker, {"status": "started"}, exclusive=True)
    assert json.loads(marker.read_text(encoding="utf-8")) == {"status": "started"}
    with pytest.raises(FileExistsError, match="dilarang mengulang"):
        _write_json_atomic(marker, {"status": "started-again"}, exclusive=True)


def test_compare_models_writes_training_oof_metrics(tmp_path, monkeypatch):
    import ai.ml.train as training

    x_train, y_train = _small_training_frame()
    monkeypatch.setattr(
        training,
        "candidate_models",
        lambda: {"Baseline": DummyClassifier(strategy="most_frequent")},
    )
    csv_path = tmp_path / "hasil_cv.csv"
    results = compare_models(x_train, y_train, output=csv_path)
    oof_path = tmp_path / "hasil_cv_oof.json"

    assert len(results) == 1
    assert results.loc[0, "model"] == "Baseline"
    assert "fold_1_macro_f1" in results.columns
    assert "fold_5_recall_tinggi" in results.columns
    assert "cv_recall_tinggi_mean" in results.columns
    assert csv_path.is_file()
    assert oof_path.is_file()
    details = json.loads(oof_path.read_text(encoding="utf-8"))
    assert details["evaluation"].startswith("training-only")
    assert details["models"]["Baseline"]["confusion_matrix"]
    assert details["models"]["Baseline"]["recall_tinggi"] == 0


def test_compare_improvements_uses_prior_baseline_and_nested_training_cv(tmp_path):
    from ai.ml.improve import compare_improvements

    x_train, y_train = _small_training_frame(samples_per_class=7)
    support = {label: 7 for label in CLASS_LABELS}
    per_class = {
        label: {"precision": 0.5, "recall": 0.5, "f1": 0.5, "support": support[label]}
        for label in CLASS_LABELS
    }
    oof_metrics = {
        "macro_f1": 0.5,
        "macro_precision": 0.5,
        "macro_recall": 0.5,
        "recall_tinggi": 0.5,
        "precision_tinggi": 0.5,
        "f1_tinggi": 0.5,
        "roc_auc_ovr_macro": 0.6,
        "tinggi_as_rendah": 1,
        "per_class": per_class,
    }
    baseline_fields = {
        "model": "LogReg",
        "cv_macro_f1_mean": 0.5,
        "cv_macro_f1_std": 0.01,
        "cv_recall_tinggi_mean": 0.5,
        "cv_recall_tinggi_std": 0.01,
        "train_macro_f1_mean": 0.55,
        "train_valid_macro_f1_gap": 0.05,
    }
    for fold in range(1, 6):
        baseline_fields[f"fold_{fold}_macro_f1"] = 0.5
        baseline_fields[f"fold_{fold}_recall_tinggi"] = 0.5
        baseline_fields[f"fold_{fold}_precision_tinggi"] = 0.5
        baseline_fields[f"fold_{fold}_f1_tinggi"] = 0.5
    baseline_csv = tmp_path / "baseline.csv"
    pd.DataFrame([baseline_fields]).to_csv(baseline_csv, index=False)
    baseline_oof = tmp_path / "baseline_oof.json"
    baseline_oof.write_text(json.dumps({"models": {"LogReg": oof_metrics}}), encoding="utf-8")
    baseline_run = tmp_path / "baseline_run.json"
    baseline_run.write_text(
        json.dumps(
            {
                "training_rows": len(x_train),
                "dataset_rows": len(x_train) + 14,
                "held_out_rows_sealed": 14,
                "cv_folds": 5,
                "cv_random_state": 42,
                "experiment_id": "ME-01-ME-02-2026-12-06",
                "split_random_state": 42,
                "stratified_test_size": 0.2,
                "training_features": list(FEATURE_NAMES),
                "class_order": list(CLASS_LABELS),
                "dataset_type": "synthetic",
                "training_data_sha256": training_data_fingerprint(x_train, y_train),
            }
        ),
        encoding="utf-8",
    )

    output = tmp_path / "hasil_perbaikan.csv"
    results = compare_improvements(
        x_train,
        y_train,
        output=output,
        baseline_csv=baseline_csv,
        baseline_oof=baseline_oof,
        baseline_run=baseline_run,
    )

    assert set(results["strategy"]) == {
        "LogReg_initial",
        "class_weight_none",
        "class_weight_high_2",
        "grid_search_C",
    }
    assert results.loc[results["strategy"] == "grid_search_C", "fold_5_macro_f1"].notna().all()
    assert output.is_file()
    assert (tmp_path / "hasil_perbaikan_oof.json").is_file()
    assert (tmp_path / "hasil_perbaikan_run.json").is_file()
    metadata = json.loads((tmp_path / "hasil_perbaikan_run.json").read_text(encoding="utf-8"))
    assert metadata["held_out_usage"].startswith("excluded")
    baseline_result = results.loc[results["strategy"] == "LogReg_initial"].iloc[0]
    assert baseline_result["tinggi_as_rendah_oof"] == 1
    assert all(
        pd.isna(baseline_result[f"fold_{fold}_tinggi_as_rendah"])
        for fold in range(1, 6)
    )

    changed_x_train = x_train.copy()
    changed_x_train.iloc[0, 0] += 0.25
    with pytest.raises(ValueError, match="Fingerprint data training berbeda"):
        compare_improvements(
            changed_x_train,
            y_train,
            output=None,
            baseline_csv=baseline_csv,
            baseline_oof=baseline_oof,
            baseline_run=baseline_run,
        )


def test_analyze_errors_counts_directions_and_suppresses_small_profiles():
    features = pd.DataFrame(
        [[i + j for j in range(len(FEATURE_NAMES))] for i in range(6)],
        columns=FEATURE_NAMES,
    )
    result = analyze_errors(
        features,
        ["tinggi", "tinggi", "sedang", "rendah", "rendah", "tinggi"],
        ["sedang", "rendah", "tinggi", "sedang", "rendah", "tinggi"],
        probabilities=[
            [0.1, 0.7, 0.2], [0.7, 0.2, 0.1], [0.1, 0.2, 0.7],
            [0.2, 0.7, 0.1], [0.8, 0.1, 0.1], [0.1, 0.2, 0.7],
        ],
    )
    assert result["confusion_matrix"] == [[1, 1, 0], [0, 0, 1], [1, 1, 1]]
    assert result["high_to_medium"] == 1
    assert result["high_to_low"] == 1
    assert result["medium_to_high"] == 1
    assert result["low_to_medium"] == 1
    assert result["bidirectional_error_pairs"][0] == {"classes": ["sedang", "tinggi"], "count": 2}
    one_case = next(row for row in result["feature_profiles"] if row["group"] == "high_to_low")
    assert one_case["status"] == "suppressed_small_group"
    assert one_case["mean"] is None


@pytest.mark.parametrize(
    "changes,match",
    [
        ({"feature_columns": list(reversed(FEATURE_NAMES))}, "urutan FEATURE_NAMES"),
        ({"y_pred": ["invalid"]}, "di luar kelas kontrak"),
        ({"probabilities": [[0.5, 0.5]]}, "satu kolom per kelas"),
        ({"class_labels": list(reversed(CLASS_LABELS))}, "Urutan kelas"),
    ],
)
def test_analyze_errors_rejects_invalid_schema(changes, match):
    features = pd.DataFrame([[0] * len(FEATURE_NAMES)], columns=FEATURE_NAMES)
    kwargs = {
        "features": features,
        "y_true": ["tinggi"],
        "y_pred": ["tinggi"],
        "probabilities": [[0.0, 0.0, 1.0]],
        "class_labels": CLASS_LABELS,
    }
    if "feature_columns" in changes:
        kwargs["features"] = features.loc[:, changes["feature_columns"]]
    else:
        kwargs.update({key: value for key, value in changes.items() if key != "feature_columns"})
    with pytest.raises(ValueError, match=match):
        analyze_errors(**kwargs)


def test_saved_me07_analysis_uses_oof_and_saved_aggregate_without_evaluation(tmp_path, monkeypatch):
    import ai.ml.evaluate as evaluation

    def forbidden(*args, **kwargs):
        raise AssertionError("ME-07 must not repeat holdout evaluation or fit a model")

    monkeypatch.setattr(evaluation, "run_final_evaluation", forbidden)
    monkeypatch.setattr(evaluation, "train_selected", forbidden, raising=False)
    report = analyze_saved_oof_errors(output_dir=tmp_path)
    assert report["training_oof"]["analysis"]["confusion_matrix"] == [
        [214, 52, 2], [54, 146, 49], [1, 25, 97]
    ]
    final = report["me06_holdout_aggregate_only"]
    assert final["confusion_matrix"] == [[55, 12, 0], [11, 36, 15], [0, 7, 24]]
    assert final["sample_level_features_or_predictions"].startswith("unavailable")
    assert (tmp_path / "hasil_analisis_error_me07.json").is_file()
    assert (tmp_path / "hasil_analisis_error_pairs_me07.csv").is_file()
    assert (tmp_path / "hasil_analisis_error_profiles_me07.csv").is_file()
