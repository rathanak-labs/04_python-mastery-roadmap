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



## 15. The learning problem as function estimation

A supervised dataset is a collection of examples:

```text
feature row x_i  ------------------+
                                   |
                                   v
                              learning
                                   |
label y_i -------------------------+
                                   |
                                   v
                         fitted model f_theta
                                   |
new feature row x_new ------------+
                                   |
                                   v
                         prediction f_theta(x_new)
```

The model family defines which functions are possible. Training chooses parameters `theta` that make predictions fit the training examples according to a loss function. For a regression task, squared error is a common loss. For classification, logistic loss (cross-entropy) is common.

A simplified objective is:

```text
choose parameters theta to minimize:
    average training loss + regularization penalty
```

The loss measures disagreement with labels. The regularization term discourages overly complex parameter settings. This is an optimization problem: the learning algorithm searches parameter space for a useful solution. The details differ by estimator—linear models, trees, nearest neighbors, and neural networks do not learn in the same way.

Do not confuse:
- **Model:** the function family and its learned state.
- **Algorithm/estimator:** the procedure that fits a model from data.
- **Hyperparameter:** a configuration chosen outside the ordinary fit step, such as tree depth or regularization strength.
- **Parameter:** a value learned during fitting, such as a linear coefficient.
- **Prediction:** the output for an input row.
- **Decision threshold:** the rule that converts a score or probability into an action/class.

## 16. Generalization, bias, variance, and regularization

The goal is not to memorize the training set. The goal is to perform well on new examples drawn from the population that matters.

A model with too little flexibility may miss real structure (high bias). A model that is too sensitive to the particular training sample may fit noise (high variance). Increasing model complexity can reduce training error while worsening validation error.

Regularization constrains model complexity. For example, L1 penalties can encourage sparse coefficients, while L2 penalties shrink coefficients toward zero. Regularization strength is a hyperparameter and should be selected using validation data or cross-validation—not the final test set.

A useful diagnostic is to compare training and validation performance:
- Both poor: the model may be underfitting, features may be weak, or the task/data may be noisy.
- Training strong, validation poor: overfitting, leakage assumptions, distribution mismatch, or an unsuitable split may be present.
- Both strong: verify the split is valid and that the metric reflects the real deployment cost.

These are diagnostic clues, not proofs. A suspiciously excellent score can indicate leakage or duplicate entities across splits.

## 17. Validation, cross-validation, and model selection

The final test set estimates performance after choices have been made. It must not become a repeated feedback signal during model development.

A common structure is:

```text
All labeled data
   |
   +--> training data --> fit candidates / cross-validation
   |
   +--> validation data --> choose model and threshold (when needed)
   |
   +--> final test data --> one final evaluation
```

In smaller datasets, cross-validation can use the training portion more efficiently. In k-fold cross-validation, the training portion is divided into k folds. Each fold is held out once while the estimator is fitted on the remaining folds. Report the distribution of fold scores, not just a single attractive number.

Use splitters that reflect data generation:
- Stratified folds for class labels when class proportions matter.
- Group-aware folds when multiple rows belong to the same person, customer, device, or household.
- Time-ordered validation when predicting the future from the past.
- Spatial or site-based validation when deployment involves new locations.

Cross-validation does not repair a bad target, a biased sample, or a leakage-prone feature. Every data-dependent transformation must be inside the fitted pipeline so each fold learns it only from that fold's training partition.

## 18. Classification thresholds, calibration, and error costs

Many classifiers produce scores or estimated probabilities. A threshold converts those values into a class decision. The default threshold is a convention, not a law.

Lowering a positive-class threshold often increases recall and can reduce precision; raising it often does the reverse. Choose a threshold using validation data and the actual costs of false positives and false negatives. Do not optimize a threshold on the final test set.

A probability is calibrated when, among predictions assigned probability near 0.8, roughly 80% of those outcomes occur over a sufficiently large and relevant sample. Good ranking and good calibration are different properties. ROC-AUC measures ranking across thresholds; it does not prove that predicted probabilities are reliable.

For rare positive outcomes, precision-recall analysis can be more informative than accuracy alone. Always state which class is considered positive and inspect the confusion matrix with its class order.

## 19. Feature engineering and representation

A model can only use information represented in its inputs. Feature engineering turns raw fields into model-ready representations:
- Parse dates into meaningful calendar or elapsed-time features.
- Encode categories using a method suitable for their cardinality and model.
- Scale numeric features when the estimator is sensitive to feature magnitude.
- Transform skewed variables only when the transformation is justified and fitted safely.
- Preserve missingness when the fact that a value is absent may carry information, while avoiding accidental leakage from the missingness process.

One-hot encoding creates indicator columns for categories. It is useful for many linear models, but can expand a high-cardinality feature substantially. Tree-based estimators may not need standard scaling, while distance-based and regularized linear estimators often do.

Feature engineering should respect the time at which a prediction is made. A feature calculated using events that happen after the target decision is a future-information leak, even if the column looks innocuous.

## 20. Leakage patterns and how to find them

Leakage is not limited to scaling before splitting. Common patterns include:
- A post-outcome field included as a feature.
- Duplicate records or the same customer appearing in both train and test when the deployment unit is a new customer.
- Aggregates computed over the full dataset, including future rows.
- Target encoding performed before cross-validation.
- Human decisions influenced by the target and then reused as “independent” features.
- Selecting features or thresholds after repeatedly inspecting final test performance.

For each feature, ask: “Would this value truly be available at the exact moment this prediction is made?” Then document the answer. Validate split logic at the entity and time level, not only by checking row counts.

## 21. Interpretability and feature importance

Interpretability methods answer different questions:
- Linear coefficients describe the fitted model on its encoded feature scale.
- Tree impurity importance measures how a feature was used by a particular fitted tree ensemble and can favor features with many possible split points.
- Permutation importance measures the drop in a chosen score when a feature is shuffled on evaluation data.
- Partial dependence and related methods examine model response under constructed feature settings.

These are descriptions of model behavior, not automatically causal explanations. Correlated features can share or obscure importance. A global summary may hide subgroup errors. Explainability plots should be accompanied by the evaluation population, metric, and known limitations.

When a decision affects people, pair model explanations with governance, domain review, appeal mechanisms, and human accountability. Do not present a feature-importance ranking as proof that changing a feature will change the outcome.

## 22. Reproducible model artifacts and safe persistence

A reproducible experiment records:
- Dataset identity, version, extraction time, and allowed-use conditions.
- Target definition, feature definitions, and exclusions.
- Split strategy, random seeds, and group/time boundaries.
- Preprocessing and estimator configuration.
- Package versions, training code revision, metrics, and evaluation population.
- The artifact's intended purpose, limitations, and owner.

Persist the preprocessing and estimator together so inference applies the same transformations used during training. Scikit-learn's persistence options have different portability and security properties. Pickle-based formats can execute arbitrary code when loaded; never load an untrusted model artifact. Prefer trusted registries, checksums/signatures, controlled environments, and documented version compatibility.

A saved model is not a complete deployment. The feature-generation contract, schema validation, threshold, dependency environment, and fallback behavior are also part of the system.

## 23. Monitoring after deployment

Model quality can degrade when the input population or relationship between features and target changes.

- **Data/schema drift:** field types, missingness, category values, or distributions change.
- **Concept drift:** the relationship between inputs and outcomes changes.
- **Operational failure:** prediction latency, service errors, or unavailable dependencies violate the serving contract.
- **Feedback delay:** true labels arrive later, so immediate accuracy is not observable.

Monitor input quality, missing/unknown categories, prediction distributions, latency, failures, and—when labels arrive—outcome metrics and subgroup performance. Define alert thresholds and owners before launch. Retraining should be triggered by evidence and a controlled evaluation process, not by an automatic timer alone.

Monitor the full decision process. If people override predictions, record that feedback carefully; the observed labels may reflect the model-influenced intervention rather than an unbiased view of reality.

## 24. Complexity, compute, and deployment trade-offs

Training cost depends on the algorithm, number of rows, feature count, number of iterations, and hardware. Prediction cost may differ substantially from training cost. A model that is slightly more accurate but far slower or harder to maintain may be a poor operational choice.

Measure:
- Training duration and peak memory.
- Prediction throughput and latency at realistic batch sizes.
- Model artifact size and cold-start time.
- Feature-generation and data-fetching costs.
- Quality across relevant subgroups and time windows.

Start with simple models and optimize only after profiling. A scikit-learn pipeline is often appropriate for tabular CPU workflows; deep learning infrastructure is not automatically justified by a dataset's size or complexity.

## 25. Execution and memory model

A pandas or NumPy feature table is passed to an estimator. During `fit`, the estimator may allocate arrays, calculate statistics, and store learned parameters. A pipeline owns a sequence of transformers and a final estimator. During `predict`, it applies the stored transformations in order and passes the transformed values to the final estimator.

```text
X_train, y_train
       |
       v
Pipeline.fit()
       |
       +--> imputer learns training medians
       |
       +--> scaler learns training means/scales
       |
       +--> estimator learns parameters
                    |
                    v
             fitted pipeline
                    |
X_new --------------+
       |
       v
Pipeline.predict()
       |
       +--> stored imputer transform
       +--> stored scaler transform
       +--> estimator prediction
```

The exact copies, data layouts, and native allocations depend on the estimator and input representation. Python object references do not imply that a large numeric matrix is copied at every step, nor do they guarantee zero-copy processing. Profile real workloads and avoid assuming implementation details.

## 26. Practice progression and professional checklist

1. **Beginner:** calculate a majority-class baseline and its confusion matrix.
2. **Easy:** train a simple classifier using a train/test split.
3. **Intermediate:** put imputation, encoding, and scaling inside a pipeline.
4. **Advanced:** compare cross-validation results and tune a threshold on validation data.
5. **Interview:** diagnose a suspiciously perfect score and design a group/time-aware split.
6. **Real-world project:** create a model card and reproducible training/evaluation pipeline with monitoring, rollback, and human review.

Before accepting a model, verify:
- The target corresponds to a real decision and is measured correctly.
- Features are available at prediction time.
- The split reflects deployment.
- Preprocessing is fitted only on training folds.
- A baseline and relevant metrics are reported.
- Error costs, subgroup results, and limitations are documented.
- The model can be monitored, challenged, and safely withdrawn.

## 27. Interview prompts, flashcards, mini quiz, and challenge

**Interview prompts**
- Explain empirical risk minimization and the role of a loss function.
- Parameters versus hyperparameters?
- Why can training accuracy increase while generalization gets worse?
- When is group-aware or time-aware validation necessary?
- What is the difference between discrimination/ranking and calibration?
- Why is feature importance not a causal explanation?
- What would you monitor after deployment?

**Flashcards**
- Q: What is regularization? A: A penalty or constraint that discourages overly complex fitted models.
- Q: What is cross-validation? A: Repeated fitting/evaluation across folds of a development dataset.
- Q: What is calibration? A: Agreement between predicted probabilities and observed frequencies.
- Q: What is concept drift? A: A change in the relationship between inputs and target outcomes.
- Q: Why persist preprocessing with a model? A: Inference must apply the same learned transformations as training.

**Mini quiz**
1. Why must a target-derived feature be treated with suspicion?
2. What is the difference between a parameter and a hyperparameter?
3. Why does a high ROC-AUC not guarantee calibrated probabilities?
4. What split should you consider when customers contribute multiple rows?
5. Why is an untrusted pickle model artifact dangerous?

**Challenge: production-style model evaluation**

Choose a non-sensitive, appropriately licensed dataset. Define a prediction moment and target. Build a baseline and a pipeline. Choose a split that mirrors deployment. Compare relevant metrics and inspect errors by subgroup. Record the dataset and environment versions. Write a model card describing intended use, out-of-scope use, limitations, monitoring, human oversight, and rollback conditions.

## Official documentation

- [scikit-learn: supervised learning](https://scikit-learn.org/stable/supervised_learning.html)
- [scikit-learn: cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- [scikit-learn: preprocessing](https://scikit-learn.org/stable/modules/preprocessing.html)
- [scikit-learn: model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [scikit-learn: calibration](https://scikit-learn.org/stable/modules/calibration.html)
- [scikit-learn: model persistence](https://scikit-learn.org/stable/model_persistence.html)
- [Google: Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml)
