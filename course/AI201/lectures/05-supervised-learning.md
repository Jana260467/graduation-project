# Unit 5 – Supervised learning and model evaluation

**Outcome:** LO05 · **Reading:** AIMA Ch. 19.1–19.4, 19.7 · **Weeks:** 8–9

## 5.1 Supervised learning
Given training examples (x, y) produced by an unknown function f, find a **hypothesis** h that
approximates f and **generalises** to new x. *Classification*: y is a category; *regression*: y is a number.

## 5.2 Decision trees
Each internal node tests a feature, each leaf gives a class. Learn greedily: choose the feature with the highest
**information gain** = entropy before split − weighted entropy after split, where
Entropy(S) = −Σ pᵢ log₂ pᵢ. A pure node has entropy 0; a 50/50 binary node has entropy 1.
Deep trees memorise noise → **prune** or limit depth.

## 5.3 k-nearest neighbours
Classify x by the majority label of its k closest training examples. No training phase; prediction is costly.
Small k → noisy, over-fits; large k → smooth, may under-fit. Features must be **scaled**, otherwise
the feature with the largest range dominates the distance.

## 5.4 Over-fitting and under-fitting
- **Under-fitting (high bias):** model too simple; training and test error both high.
- **Over-fitting (high variance):** model fits noise; training error low, test error high.
- Remedies for over-fitting: more data, simpler model, regularisation, pruning, early stopping.

## 5.5 Evaluating a model honestly
- Split into **training / validation / test**. The test set is used **once**, at the end.
- **k-fold cross-validation:** split into k folds, train on k−1, validate on the remaining one, rotate, average.
  Gives a more reliable estimate when data is small.
- **Data leakage:** any information from the test set reaching training (e.g. scaling on the full dataset
  before splitting) gives over-optimistic scores.

## 5.6 Metrics for classification
Confusion matrix: TP, FP, FN, TN.
- Accuracy = (TP + TN) / all — misleading on **imbalanced** data.
- Precision = TP / (TP + FP) — "of the predicted positives, how many are right?"
- Recall = TP / (TP + FN) — "of the real positives, how many did we find?"
- F1 = 2PR / (P + R).

**Worked example.** 1,000 transactions, 10 are fraud. A model that always says "not fraud" has 99% accuracy
and 0% recall. Model B: TP=8, FP=40, FN=2 → precision 8/48 ≈ 0.17, recall 0.8. For fraud, recall usually matters more,
but the cost of false alarms decides the threshold.

## Key points
- The goal is generalisation, not training accuracy.
- Choose the metric from the cost of each error type; accuracy alone is rarely enough.
- Keep the test set untouched; use cross-validation for model selection.
