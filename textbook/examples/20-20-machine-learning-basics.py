"""Runnable scikit-learn classification workflow for Chapter 20.

Install the optional dependency with: pip install scikit-learn
The dataset is bundled with scikit-learn; no network download is required.
"""
from sklearn.datasets import load_breast_cancer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def build_classifier():
    """Return a pipeline that fits preprocessing only on its training rows."""
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegression(max_iter=2_000, random_state=42),
    )


def main() -> None:
    dataset = load_breast_cancer(as_frame=True)
    features = dataset.data
    labels = dataset.target

    # Keep a final holdout separate from model selection and cross-validation.
    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    # Each fold fits a fresh copy of the complete pipeline.
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    pipeline = build_classifier()
    fold_scores = cross_val_score(
        pipeline,
        X_train,
        y_train,
        cv=folds,
        scoring="f1",
    )
    assert len(fold_scores) == 5
    assert all(0.0 <= score <= 1.0 for score in fold_scores)

    # Compare the fitted model with a simple majority-class baseline.
    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(X_train, y_train)
    baseline_predictions = baseline.predict(X_test)

    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    baseline_accuracy = accuracy_score(y_test, baseline_predictions)
    model_accuracy = accuracy_score(y_test, predictions)
    model_f1 = f1_score(y_test, predictions, zero_division=0)
    matrix = confusion_matrix(y_test, predictions)

    assert matrix.shape == (2, 2)
    assert 0.0 <= baseline_accuracy <= 1.0
    assert 0.0 <= model_accuracy <= 1.0
    assert 0.0 <= model_f1 <= 1.0

    print(f"cross-validation F1 mean: {fold_scores.mean():.3f}")
    print(f"baseline holdout accuracy: {baseline_accuracy:.3f}")
    print(f"pipeline holdout accuracy: {model_accuracy:.3f}")
    print(f"pipeline holdout F1: {model_f1:.3f}")
    print(f"confusion matrix (labels {list(dataset.target_names)}):")
    print(matrix)


if __name__ == "__main__":
    main()
