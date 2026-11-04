"""TL9 guided evaluation of both detectors on fixed engineered-feature snapshots.

Each vector is [packets/s, bytes/packet], derived as in the two raw-flow programs.
Fit each scale on its own reference/training vectors, never evaluation cases.
Novelty uses normal-reference distance > threshold. Supervised uses nearest label.
Changing thresholds on this tiny labelled set is practice, not unbiased final testing.
Python 3; built-ins only. These labels and records are fictional.
"""

normal_reference = [
    {"name": "N1", "vector": [10, 100], "attack": False},
    {"name": "N2", "vector": [20, 100], "attack": False},
    {"name": "N3", "vector": [10, 300], "attack": False},
    {"name": "N4", "vector": [20, 300], "attack": False},
]
labelled_training = [
    {"name": "T1", "vector": [10, 100], "attack": False},
    {"name": "T2", "vector": [20, 100], "attack": False},
    {"name": "T3", "vector": [10, 300], "attack": False},
    {"name": "T4", "vector": [20, 300], "attack": False},
    {"name": "T5", "vector": [40, 100], "attack": True},
    {"name": "T6", "vector": [20, 500], "attack": True},
]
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
threshold = 0.75


def fit_scale(vectors):
    if len(vectors) == 0:
        return None
    rates = []
    sizes = []
    for vector in vectors:
        rates.append(vector[0])
        sizes.append(vector[1])
    minimum = [min(rates), min(sizes)]
    ranges = [max(rates) - min(rates), max(sizes) - min(sizes)]
    if ranges[0] == 0 or ranges[1] == 0:
        return None
    return {"minimum": minimum, "ranges": ranges}


def scale_vector(vector, model):
    return [(vector[0] - model["minimum"][0]) / model["ranges"][0],
            (vector[1] - model["minimum"][1]) / model["ranges"][1]]


def nearest_label(vector, training):
    best = None
    for row in training:
        distance = ((vector[0] - row["vector"][0]) ** 2
                    + (vector[1] - row["vector"][1]) ** 2) ** 0.5
        if best is None or distance < best["distance"]:
            best = {"name": row["name"], "distance": distance, "attack": row["attack"]}
    return best


def safe_ratio(numerator, denominator):
    if denominator == 0:
        return None
    return numerator / denominator


def evaluate(reference, method, cutoff):
    vectors = []
    for row in reference:
        vectors.append(row["vector"])
    model = fit_scale(vectors)
    if model is None:
        return {"model": None, "rows": [], "counts": None, "metrics": None}
    training = []
    for row in reference:
        training.append({"name": row["name"], "attack": row["attack"],
                         "vector": scale_vector(row["vector"], model)})
    counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
    rows = []
    for case in cases:
        nearest = nearest_label(scale_vector(case["vector"], model), training)
        if method == "novelty":
            flag = nearest["distance"] > cutoff
        else:
            flag = nearest["attack"]
        if flag:
            outcome = "TP" if case["actual"] else "FP"
        else:
            outcome = "FN" if case["actual"] else "TN"
        counts[outcome] = counts[outcome] + 1
        rows.append({"name": case["name"], "flag": flag, "nearest": nearest, "outcome": outcome})
    tp, fp, fn, tn = counts["TP"], counts["FP"], counts["FN"], counts["TN"]
    metrics = {"precision": safe_ratio(tp, tp + fp), "recall": safe_ratio(tp, tp + fn),
               "false_positive_rate": safe_ratio(fp, fp + tn), "accuracy": safe_ratio(tp + tn, tp + fp + fn + tn),
               "f1": safe_ratio(2 * tp, 2 * tp + fp + fn)}
    return {"model": model, "rows": rows, "counts": counts, "metrics": metrics}


reports = {"novelty": evaluate(normal_reference, "novelty", threshold),
           "supervised": evaluate(labelled_training, "supervised", threshold)}
for method in reports:
    report = reports[method]
    print(method, "| Counts:", report["counts"], "| Metrics:", report["metrics"])
    for row in report["rows"]:
        print(row["name"], "| Flag:", row["flag"], "| Nearest:", row["nearest"]["name"], "|", row["outcome"])
print("Matching counts in this tiny set do not establish equal general performance.")
