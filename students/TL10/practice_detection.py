"""TL10: compare a rate-only z-score rule with two-feature nearest novelty.

Separate fixed reference vectors [packets/s, bytes/packet] from labelled cases.
Population SD and normal-reference min/max scaling follow TL8/TL9.
Strict thresholds: equality is not flagged. Zero required spread is undefined.
Labels evaluate predictions only. Python 3; built-ins only; fictional records.
"""

reference = [[10, 100], [20, 100], [10, 300], [20, 300]]
cases = [
    {"name": "A", "vector": [10, 100], "actual": False},
    {"name": "B", "vector": [20, 300], "actual": False},
    {"name": "C", "vector": [15, 200], "actual": False},
    {"name": "D", "vector": [40, 100], "actual": True},
    {"name": "E", "vector": [10, 700], "actual": True},
    {"name": "F", "vector": [25, 100], "actual": False},
    {"name": "G", "vector": [20, 500], "actual": True},
    {"name": "H", "vector": [12, 100], "actual": True},
]
z_threshold = 2
novelty_threshold = 0.75


def fit_reference(vectors):
    if len(vectors) == 0:
        return None
    rates = []
    sizes = []
    for vector in vectors:
        rates.append(vector[0])
        sizes.append(vector[1])
    mean = sum(rates) / len(rates)
    squared_total = 0
    for rate in rates:
        squared_total = squared_total + (rate - mean) ** 2
    sd = (squared_total / len(rates)) ** 0.5
    minimum = [min(rates), min(sizes)]
    ranges = [max(rates) - min(rates), max(sizes) - min(sizes)]
    return {"mean": mean, "sd": sd, "minimum": minimum, "ranges": ranges}


def scale(vector, model):
    return [(vector[0] - model["minimum"][0]) / model["ranges"][0],
            (vector[1] - model["minimum"][1]) / model["ranges"][1]]


def score(vector, model, references):
    z = None
    distance = None
    if model is not None:
        if model["sd"] != 0:
            z = (vector[0] - model["mean"]) / model["sd"]
        if model["ranges"][0] != 0 and model["ranges"][1] != 0:
            query = scale(vector, model)
            for item in references:
                point = scale(item, model)
                candidate = ((query[0] - point[0]) ** 2 + (query[1] - point[1]) ** 2) ** 0.5
                if distance is None or candidate < distance:
                    distance = candidate
    return {"z": z, "distance": distance}


def safe_ratio(numerator, denominator):
    if denominator == 0:
        return None
    return numerator / denominator


def report(method, model, references, cutoff):
    valid = model is not None
    if valid:
        if method == "zscore":
            valid = model["sd"] != 0
        else:
            valid = model["ranges"][0] != 0 and model["ranges"][1] != 0
    if not valid:
        return {"rows": [], "counts": None, "metrics": None}
    counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
    rows = []
    for case in cases:
        values = score(case["vector"], model, references)
        flag = abs(values["z"]) > cutoff if method == "zscore" else values["distance"] > cutoff
        if flag:
            outcome = "TP" if case["actual"] else "FP"
        else:
            outcome = "FN" if case["actual"] else "TN"
        counts[outcome] = counts[outcome] + 1
        rows.append({"name": case["name"], "z": values["z"], "distance": values["distance"],
                     "flag": flag, "outcome": outcome})
    tp, fp, fn, tn = counts["TP"], counts["FP"], counts["FN"], counts["TN"]
    metrics = {"precision": safe_ratio(tp, tp + fp), "recall": safe_ratio(tp, tp + fn),
               "false_positive_rate": safe_ratio(fp, fp + tn), "accuracy": safe_ratio(tp + tn, tp + fp + fn + tn),
               "f1": safe_ratio(2 * tp, 2 * tp + fp + fn)}
    return {"rows": rows, "counts": counts, "metrics": metrics}


model = fit_reference(reference)
reports = {"zscore": report("zscore", model, reference, z_threshold),
           "novelty": report("novelty", model, reference, novelty_threshold)}
print("Fitted reference:", model)
for method in reports:
    print(method, "|", reports[method])
print("The methods use different feature sets; this tiny comparison does not establish universal superiority.")
