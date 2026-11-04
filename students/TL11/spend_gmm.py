"""TL11: train a TWO-component, ONE-dimensional Gaussian mixture with EM.

Uses spend/100 only, not the DBSCAN example's two-feature distance space.
Classroom initialisation: means2/7, variances4/4, weights.5/.5; eight updates.
Variance floor prevents singular fits; final responsibilities are recomputed.
math is Python's standard library; no third-party packages. Fictional data.
"""
import math

spend_values = [100, 100, 200, 200, 700, 700, 800, 800, 400]
values = [spend / 100 for spend in spend_values]
iterations = 8
variance_floor = 0.25
query_spend = 575


def responsibilities(value, model):
    log_scores = []
    for k in range(2):
        variance = model["variances"][k]
        log_score = (math.log(model["weights"][k])
                     - 0.5 * (math.log(2 * math.pi * variance)
                              + (value - model["means"][k]) ** 2 / variance))
        log_scores.append(log_score)
    shift = max(log_scores)
    scores = [math.exp(score - shift) for score in log_scores]
    total = sum(scores)
    return [score / total for score in scores]


def log_likelihood(data, model):
    total = 0
    for value in data:
        logs = []
        for k in range(2):
            variance = model["variances"][k]
            logs.append(math.log(model["weights"][k])
                        - 0.5 * (math.log(2 * math.pi * variance)
                                 + (value - model["means"][k]) ** 2 / variance))
        shift = max(logs)
        total = total + shift + math.log(sum(math.exp(score - shift) for score in logs))
    return total


def fit_gmm(data, steps, floor):
    if len(data) == 0:
        return None
    model = {"means": [2, 7], "variances": [4, 4], "weights": [0.5, 0.5]}
    history = [{"step": 0, "log_likelihood": log_likelihood(data, model)}]
    for step in range(steps):
        rows = [responsibilities(value, model) for value in data]  # E step
        masses = [sum(row[k] for row in rows) for k in range(2)]
        if any(mass == 0 for mass in masses):
            return None  # Collapsed component: change initialisation/model.
        means = []
        variances = []
        weights = []
        for k in range(2):  # M step: update using fractional memberships.
            mean = sum(rows[i][k] * data[i] for i in range(len(data))) / masses[k]
            variance = sum(rows[i][k] * (data[i] - mean) ** 2 for i in range(len(data))) / masses[k]
            means.append(mean)
            variances.append(max(variance, floor))
            weights.append(masses[k] / len(data))
        model = {"means": means, "variances": variances, "weights": weights}
        history.append({"step": step + 1, "log_likelihood": log_likelihood(data, model)})
    final_rows = [responsibilities(value, model) for value in data]
    labels = [0 if row[0] >= row[1] else 1 for row in final_rows]
    return {"model": model, "rows": final_rows, "labels": labels, "history": history}


result = fit_gmm(values, iterations, variance_floor)
if result is None:
    print("Fit unavailable: empty data or a collapsed component. Review the model.")
else:
    print("Fitted model:", result["model"])
    print("Log-likelihood history:", result["history"])
    for i in range(len(values)):
        print(spend_values[i], result["rows"][i], "largest-responsibility component:", result["labels"][i])
    print("Separate query:", query_spend, responsibilities(query_spend / 100, result["model"]))
    print("These memberships are model-based responsibilities, not known customer types or purchase probabilities.")
