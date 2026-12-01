# A transparent baseline classifier; no ML framework required.
from collections import Counter


labels = ["spam", "ham", "ham", "ham", "spam"]
baseline = Counter(labels).most_common(1)[0][0]
predictions = [baseline] * len(labels)
accuracy = sum(a == b for a, b in zip(labels, predictions, strict=True)) / len(labels)
assert baseline == "ham"
print(f"majority-class baseline accuracy: {accuracy:.2f}")
# Split before fitting preprocessing; compare every model against a baseline.
