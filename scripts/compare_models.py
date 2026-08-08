"""So sánh Logistic Regression và XGBoost trên split 60/20/20 cố định."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import sklearn
import xgboost
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from xgboost import XGBClassifier

import _bootstrap  # noqa: F401

from src.config import COURSES, MAJORS, ROOT_DIR
from src.data_loader import load_raw_data, pivot_student_scores
from src.evaluation import (
    align_probabilities,
    classification_metrics,
)
from src.rule_quality import stratified_rule_splits


@dataclass(frozen=True)
class ExperimentResult:
    name: str
    best_params: dict
    cv_f1_mean: float
    cv_f1_std: float
    validation: dict[str, float]
    test: dict[str, float]


def _evaluate_string_labels(model, frame) -> dict[str, float]:
    raw_probabilities = model.predict_proba(frame[COURSES])
    probabilities = align_probabilities(raw_probabilities, model.classes_, MAJORS)
    return classification_metrics(frame["major"].to_numpy(), probabilities, MAJORS)


def _evaluate_encoded_labels(
    model, encoder: LabelEncoder, frame
) -> dict[str, float]:
    raw_probabilities = model.predict_proba(frame[COURSES])
    source_classes = encoder.inverse_transform(model.classes_)
    probabilities = align_probabilities(raw_probabilities, source_classes, MAJORS)
    return classification_metrics(frame["major"].to_numpy(), probabilities, MAJORS)


def _search_result(name: str, search, validation, test, encoder=None):
    index = search.best_index_

    def evaluate(frame):
        if encoder is None:
            return _evaluate_string_labels(search.best_estimator_, frame)
        return _evaluate_encoded_labels(search.best_estimator_, encoder, frame)

    return ExperimentResult(
        name=name,
        best_params=search.best_params_,
        cv_f1_mean=float(search.best_score_),
        cv_f1_std=float(search.cv_results_["std_test_score"][index]),
        validation=evaluate(validation),
        test=evaluate(test),
    )


def run_experiments(random_state: int = 42) -> tuple[list[ExperimentResult], dict]:
    wide = pivot_student_scores(load_raw_data()).reset_index(drop=True)
    splits = stratified_rule_splits(wide, random_state=random_state)
    train = wide.iloc[splits["train"]]
    validation = wide.iloc[splits["validation"]]
    test = wide.iloc[splits["test"]]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=random_state)

    logistic = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "model",
                LogisticRegression(
                    max_iter=5_000,
                    class_weight="balanced",
                    random_state=random_state,
                ),
            ),
        ]
    )
    logistic_search = GridSearchCV(
        logistic,
        {"model__C": [0.03, 0.1, 0.3, 1.0, 3.0, 10.0]},
        scoring="f1_macro",
        cv=cv,
        n_jobs=-1,
        refit=True,
    )
    logistic_search.fit(train[COURSES], train["major"])

    encoder = LabelEncoder().fit(MAJORS)
    encoded_train = encoder.transform(train["major"])
    xgboost_model = XGBClassifier(
        objective="multi:softprob",
        num_class=len(MAJORS),
        eval_metric="mlogloss",
        random_state=random_state,
        n_jobs=-1,
    )
    xgboost_search = GridSearchCV(
        xgboost_model,
        {
            "n_estimators": [100, 200],
            "max_depth": [2, 3],
            "learning_rate": [0.03, 0.1],
            "subsample": [0.8, 1.0],
            "colsample_bytree": [0.8, 1.0],
        },
        scoring="f1_macro",
        cv=cv,
        n_jobs=-1,
        refit=True,
    )
    xgboost_search.fit(train[COURSES], encoded_train)

    results = [
        _search_result(
            "Logistic Regression", logistic_search, validation, test
        ),
        _search_result(
            "XGBoost", xgboost_search, validation, test, encoder=encoder
        ),
    ]
    metadata = {
        "random_state": random_state,
        "train_size": len(train),
        "validation_size": len(validation),
        "test_size": len(test),
        "cv_folds": 5,
        "sklearn_version": sklearn.__version__,
        "xgboost_version": xgboost.__version__,
    }
    return results, metadata


def _percent(value: float) -> str:
    return f"{value * 100:.2f}%".replace(".", ",")


def _decimal(value: float) -> str:
    return f"{value:.4f}".replace(".", ",")


def render_report(results: list[ExperimentResult], metadata: dict) -> str:
    rows = []
    for result in results:
        val = result.validation
        test = result.test
        rows.append(
            f"| {result.name} | {_percent(result.cv_f1_mean)} ± "
            f"{_percent(result.cv_f1_std)} | {_percent(val['accuracy'])} | "
            f"{_percent(val['f1_macro'])} | {_decimal(val['log_loss'])} | "
            f"{_decimal(val['brier'])} | {_percent(val['top3_accuracy'])} | "
            f"{_percent(test['accuracy'])} | {_percent(test['f1_macro'])} | "
            f"{_decimal(test['log_loss'])} | {_decimal(test['brier'])} | "
            f"{_percent(test['top3_accuracy'])} |"
        )

    details = []
    for result in results:
        params = ", ".join(
            f"`{key}={value}`" for key, value in sorted(result.best_params.items())
        )
        test = result.test
        details.extend(
            [
                f"### {result.name}",
                "",
                f"- Tham số tốt nhất: {params}.",
                f"- Test precision-macro: {_percent(test['precision_macro'])}.",
                f"- Test recall-macro: {_percent(test['recall_macro'])}.",
                f"- Test F1-weighted: {_percent(test['f1_weighted'])}.",
                "",
            ]
        )

    best = max(results, key=lambda item: item.validation["f1_macro"])
    return "\n".join(
        [
            "# Thử nghiệm Logistic Regression và XGBoost",
            "",
            "Đây là thí nghiệm so sánh bổ sung. Artifact đang được backend nạp vẫn "
            "là Random Forest tại `models/random_forest.joblib`; script này không "
            "thay đổi model production.",
            "",
            "## Thiết lập",
            "",
            "- Dữ liệu: 895 sinh viên, 14 môn học, 7 chuyên ngành.",
            f"- Split phân tầng: train {metadata['train_size']}, validation "
            f"{metadata['validation_size']}, test {metadata['test_size']}.",
            f"- `random_state = {metadata['random_state']}`.",
            f"- Thư viện: scikit-learn {metadata['sklearn_version']}, XGBoost "
            f"{metadata['xgboost_version']}.",
            f"- Chọn siêu tham số bằng {metadata['cv_folds']}-fold CV trên tập train, "
            "tối ưu F1-macro.",
            "- Validation và test không tham gia huấn luyện hoặc chọn siêu tham số.",
            "- Logistic Regression chuẩn hóa đặc trưng bằng StandardScaler.",
            "",
            "## Kết quả",
            "",
            "| Mô hình | CV F1 | Val Accuracy | Val F1 | Val Log loss | Val Brier | "
            "Val Top-3 | Test Accuracy | Test F1 | Test Log loss | Test Brier | Test Top-3 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            *rows,
            "",
            "## Chi tiết",
            "",
            *details,
            "## Kết luận",
            "",
            f"Theo F1-macro trên validation, **{best.name}** là mô hình tốt hơn trong hai "
            "mô hình thử nghiệm. Kết luận cuối cùng vẫn phải đối chiếu với Random Forest "
            "trên cùng split và không được chọn mô hình dựa trên test.",
            "",
            "Log loss và Brier càng thấp càng tốt; Accuracy, F1 và Top-3 càng cao càng tốt. "
            "Kết quả chỉ phản ánh bộ dữ liệu hiện tại, chưa chứng minh khả năng tổng quát tại "
            "một trường hoặc khóa sinh viên khác.",
            "",
            "## Tái lập",
            "",
            "```powershell",
            "python scripts/compare_models.py",
            "```",
            "",
            f"File này được sinh từ lệnh trên, `random_state={metadata['random_state']}`.",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT_DIR / "docs" / "MODEL_COMPARISON.md",
    )
    args = parser.parse_args()

    results, metadata = run_experiments(random_state=args.random_state)
    report = render_report(results, metadata)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(report)
    print(f"Đã ghi báo cáo: {args.output}")


if __name__ == "__main__":
    main()
