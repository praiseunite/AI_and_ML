"""TL8: evaluate flags against independently supplied fictional case labels.

The fixed reference is separate from this illustrative labelled comparison set.
Changing thresholds on this set is practice/tuning, not an unbiased final test.
Labels are supplied for evaluation and never enter fitting or scoring.
Metrics with zero denominators are None (undefined), not a fabricated zero.
Python 3; built-ins only. Population SD and strict abs(z) > threshold as in core.
"""

baseline = [18, 18, 22, 22]
threshold = 2
cases = [
    {"name": "A", "value": 18, "actual": False},
    {"name": "B", "value": 22, "actual": False},
    {"name": "C", "value": 24, "actual": False},
    {"name": "D", "value": 27, "actual": True},
    {"name": "E", "value": 12, "actual": True},
    {"name": "F", "value": 25, "actual": False},
    {"name": "G", "value": 23, "actual": True},
    {"name": "H", "value": 20, "actual": False},
]


def safe_ratio(numerator, denominator):
    if denominator == 0:
        return None
    return numerator / denominator


mean = sum(baseline) / len(baseline)
squared_total = 0
for value in baseline:
    squared_total = squared_total + (value - mean) ** 2
sd = (squared_total / len(baseline)) ** 0.5
counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
rows = []
metrics = None
if sd == 0:
    print("Undefined detector: reference spread is zero; no metrics calculated.")
else:
    for case in cases:
        z = (case["value"] - mean) / sd
        flag = abs(z) > threshold
        if flag:
            if case["actual"]:
                outcome = "TP"
            else:
                outcome = "FP"
        else:
            if case["actual"]:
                outcome = "FN"
            else:
                outcome = "TN"
        counts[outcome] = counts[outcome] + 1
        rows.append({"name": case["name"], "z": z, "flag": flag, "outcome": outcome})
        print(case["name"], "| z:", z, "| Flag:", flag, "| Actual anomaly:", case["actual"], "|", outcome)
    tp = counts["TP"]
    fp = counts["FP"]
    fn = counts["FN"]
    tn = counts["TN"]
    metrics = {"precision": safe_ratio(tp, tp + fp), "recall": safe_ratio(tp, tp + fn),
               "specificity": safe_ratio(tn, tn + fp), "false_positive_rate": safe_ratio(fp, fp + tn),
               "accuracy": safe_ratio(tp + tn, tp + fp + fn + tn),
               "f1": safe_ratio(2 * tp, 2 * tp + fp + fn)}
    print("Counts:", counts)
    for name in metrics:
        if metrics[name] is None:
            print(name, ": undefined (zero denominator)")
        else:
            print(name, ":", round(metrics[name], 6))
print("Threshold tuning needs a separate final evaluation set for performance claims.")
