"""TL8: flag unusual values relative to a separate reference baseline.

Population SD describes this empirical baseline: divide squared deviations by n.
Flag rule is strictly abs(z) > threshold; equality is not flagged.
Supply at least two finite reference numbers, finite queries and threshold >= 0.
Zero spread gives an undefined z-score, not a made-up normal/anomalous result.
Fictional delivery minutes; Python 3, built-ins only. A flag does not prove a cause.
"""

baseline = [18, 18, 22, 22]
observations = [18, 22, 24, 27, 12, 25, 23, 20]
threshold = 2


def fit_baseline(values):
    mean = sum(values) / len(values)
    squared_total = 0
    for value in values:
        deviation = value - mean
        squared_total = squared_total + deviation ** 2
    variance = squared_total / len(values)
    standard_deviation = variance ** 0.5
    return {"mean": mean, "variance": variance, "sd": standard_deviation}


def inspect_value(value, model, cutoff):
    if model["sd"] == 0:
        return {"value": value, "z": None, "flag": None}
    z = (value - model["mean"]) / model["sd"]
    flag = abs(z) > cutoff
    return {"value": value, "z": z, "flag": flag}


model = fit_baseline(baseline)
print("Reference mean:", model["mean"])
print("Reference population SD:", model["sd"])
print("Rule: abs(z) >", threshold, "(boundary equality is not flagged)")
results = []
for value in observations:
    result = inspect_value(value, model, threshold)
    results.append(result)
    if result["z"] is None:
        print(value, "| Undefined z-score: reference spread is zero; review the baseline.")
    else:
        print(value, "| z:", round(result["z"], 6), "| Flag:", result["flag"])
print("Baseline was fitted separately; the new observations did not change it.")
print("A score measures departure from this reference, not the probability of wrongdoing.")
