# Chapter 20 — Machine Learning Basics

**Level:** Intermediate · **Prerequisites:** Chapters 01–19 · **Python:** 3.11+

## Learning outcomes
Frame a supervised learning problem, separate features and labels, create leakage-safe splits, build a baseline, select evaluation metrics, use pipelines, and communicate model limitations.

## 1. What machine learning does
Machine learning estimates a function from examples. In supervised learning, a dataset contains features X and a target y. A model learns patterns from training data and is evaluated on data it did not use to fit those patterns.

- **Classification:** predict a category, such as spam/not spam.
- **Regression:** predict a numeric value, such as delivery time.
- **Clustering:** group observations without a supplied target.
- **Anomaly detection:** identify observations that differ from expected patterns.

A model is not automatically useful because it has high accuracy. It must solve a defined problem, use valid data, and perform acceptably under deployment conditions.

## 2. Establish a baseline
Before training a complex model, build a simple baseline. For classification, a majority-class predictor is often a useful starting point. For regression, a mean/median predictor may be appropriate. A model that cannot beat a reasonable baseline has not demonstrated value.

~~~python
from collections import Counter

labels = ["spam", "ham", "ham", "ham", "spam"]
majority_label = Counter(labels).most_common(1)[0][0]
predictions = [majority_label] * len(labels)
accuracy = sum(
    actual == predicted
    for actual, predicted in zip(labels, predictions)
) / len(labels)

print(majority_label, accuracy)  # ham, 0.6
~~~

This baseline uses the labels to illustrate the calculation. In a real experiment, the majority class must be learned from training labels only and evaluated on held-out data.

## 3. Split before fitting preprocessing
A common leakage error is to compute normalization, imputation, feature selection, or vocabulary using the entire dataset before splitting. Information from the test set then influences training.

Correct principle:
1. split data into training and test sets;
2. fit preprocessing only on training data;
3. apply the learned preprocessing to validation/test data;
4. fit the model on training data;
5. evaluate once on held-out test data after model selection.

For time-dependent data, use time-aware splits rather than random shuffling. For grouped data (multiple records per person/device), split by group when records from one group must not appear in both train and test.

## 4. Pipeline example

~~~python
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

numeric = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
)
categorical = make_pipeline(
    SimpleImputer(strategy="most_frequent"),
    OneHotEncoder(handle_unknown="ignore"),
)
preprocess = make_column_transformer(
    (numeric, ["age", "income"]),
    (categorical, ["region"]),
)
model = make_pipeline(preprocess, LogisticRegression())
~~~

The pipeline ensures preprocessing is fitted as part of the estimator's fit process. Fit the pipeline on training data and evaluate on held-out data. The example defines a workflow but needs a real labeled dataset to train.

## 5. Metrics must match the cost of errors
For classification:
- Accuracy: fraction of predictions correct; can mislead with imbalanced classes.
- Precision: of predicted positives, how many are truly positive?
- Recall: of actual positives, how many were found?
- F1: harmonic mean of precision and recall.
- ROC-AUC / PR-AUC: ranking performance across thresholds, with different strengths and interpretations.

For regression, common metrics include MAE, MSE/RMSE, and R². Units and outliers matter. Choose metrics based on the real decision cost, not which score looks best.

## 6. Overfitting and generalization
A model can memorize training examples and perform poorly on new data. This is overfitting. Compare training and validation performance, use cross-validation when appropriate, control model complexity, and avoid repeatedly tuning against the final test set. The test set is not a dashboard for endless experimentation.

## 7. Reproducibility and responsible use
Record dataset version, feature definitions, split strategy, random seeds, model configuration, package versions, and evaluation metrics. Check subgroup performance and data quality. Understand privacy, consent, bias, drift, and the consequences of false positives/negatives. A predictive correlation does not prove causation.

## 8. Common mistakes
- Data leakage from preprocessing before splitting.
- Evaluating on training data.
- Using accuracy for highly imbalanced classes without context.
- Tuning repeatedly against the final test set.
- Ignoring class imbalance or subgroup performance.
- Treating feature importance as causal explanation.
- Failing to compare with a baseline.
- Deploying a model without monitoring drift and failures.

## 9. Best practices
Start with a clear target and decision. Build a baseline. Use leakage-safe pipelines and suitable splits. Report uncertainty and subgroup performance. Keep the final test set untouched until the end. Monitor data drift and model quality after deployment. Use the simplest model that meets the need.

## 10. When to use / when not to use
Use ML when patterns are too complex for transparent rules and enough representative data exists. Prefer rules or ordinary statistics when they solve the problem more simply and transparently. Do not use ML to conceal poor data quality or to automate high-impact decisions without governance, evaluation, and human oversight.

## 11. Language comparison
- **C:** optimized numeric kernels are common; Python orchestrates ML libraries whose compute often runs in native code.
- **Java:** ML libraries and serving stacks exist; Python has a large experimentation ecosystem.
- **JavaScript:** models can be served or run in browser runtimes; training workflows are more commonly Python-based.
- **PHP:** can consume model APIs; Python is more common for model training and analysis.

## 12. Practice lab
1. Define a classification or regression problem with a measurable target.
2. Build a majority/mean baseline.
3. Split data correctly for its time/group structure.
4. Build a preprocessing pipeline.
5. Compare at least two metrics and explain the business meaning.
6. Inspect errors and subgroup performance.

**Challenge:** create a reproducible model report with data provenance, baseline, leakage-safe split, pipeline, metric rationale, error analysis, limitations, and a deployment monitoring plan.

## Interview check
- Features versus labels?
- What is data leakage?
- Why fit preprocessing on training data only?
- Precision versus recall?
- Why is accuracy misleading for imbalanced data?
- Why preserve a final test set?

## Further reading
- [scikit-learn: common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)
- [scikit-learn: model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [scikit-learn: pipelines](https://scikit-learn.org/stable/modules/compose.html)
- [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)

## 13. Line-by-line worked lab: prevent preprocessing leakage

~~~python
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

X_train, X_test, y_train, y_test = train_test_split(
    features, labels, test_size=0.2, random_state=42, stratify=labels
)
model = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
    LogisticRegression(),
)
model.fit(X_train, y_train)
score = model.score(X_test, y_test)
~~~

1. Split features and labels before fitting any data-dependent preprocessing.
2. Keep 20% for the final holdout; the fixed random_state makes this split reproducible for the same data/library conditions.
3. stratify preserves class proportions where feasible.
4. make_pipeline composes imputation, scaling, and the estimator into one object.
5. fit learns imputation/scaling parameters and model coefficients from training data only.
6. score evaluates on held-out examples without fitting on them.

features and labels must be defined from a real dataset. For temporal or grouped observations, choose a time-aware/group-aware split rather than random splitting.
## Study checkpoint

**Key takeaways**
- Define the target and decision before choosing a model.
- Split data before fitting data-dependent preprocessing.
- Choose metrics based on error costs and compare with a baseline.

**Flashcards**
- Q: What is data leakage? A: Evaluation information improperly influences model fitting or selection.
- Q: Precision? A: True positives divided by predicted positives.
- Q: Recall? A: True positives divided by actual positives.

**Mini quiz**
1. Why is accuracy misleading for imbalanced classes?
2. When should a time-based split replace random splitting?
3. Why should the final test set not be used for repeated tuning?

## 14. Production-oriented worked lab: evaluate a complete classification pipeline

This example uses a dataset bundled with scikit-learn so the workflow is reproducible without downloading a file. The target is a teaching example, not a deployable medical decision system.

~~~python
from sklearn.datasets import load_breast_cancer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

dataset = load_breast_cancer(as_frame=True)
features = dataset.data
labels = dataset.target

X_train, X_test, y_train, y_test = train_test_split(
    features,
    labels,
    test_size=0.2,
    random_state=42,
    stratify=labels,
)
model = make_pipeline(
    SimpleImputer(strategy="median"),
    StandardScaler(),
    LogisticRegression(max_iter=2_000),
)
model.fit(X_train, y_train)
predictions = model.predict(X_test)

print(confusion_matrix(y_test, predictions))
print(classification_report(y_test, predictions, target_names=dataset.target_names))
~~~

Execution walkthrough:
1. Load the feature table and target labels separately; this makes the prediction task explicit.
2. Split before fitting any preprocessing. stratify keeps class proportions similar where feasible.
3. The pipeline fits the median imputer and scaler on training rows only, then fits logistic regression.
4. predict applies the already-fitted transformations and model to held-out rows.
5. The confusion matrix exposes the types and counts of classification errors.
6. The classification report summarizes precision, recall, and F1 per class; inspect the class order and label names when interpreting it.

The test set is for final evaluation, not repeated model selection. In a real project, reserve validation or cross-validation data for model and threshold selection, choose metrics based on the harm of each error, and evaluate subgroup performance. This optional lab requires scikit-learn.

