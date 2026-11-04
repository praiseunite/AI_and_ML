"""TL8 guided comparison: median-of-halves IQR fences.

Quartiles use sorted lower/upper halves, excluding the middle item for odd n.
Use at least four finite reference values and a finite multiplier >= 0.
Other software may use different quartile conventions on the same small dataset.
Strictly outside the fences is flagged; equality is not. Zero IQR is undefined
under this teaching policy and needs review rather than an automatic class.
Python 3; built-ins only. This rule detects point departures, not their causes.
"""

baseline = [10, 11, 12, 13, 14, 15, 16, 17]
observations = [5.5, 6, 10, 18, 21.5, 22, 30]
multiplier = 1.5


def median(values):
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def fit_fences(values, factor):
    ordered = sorted(values)
    middle = len(ordered) // 2
    lower_half = ordered[:middle]
    if len(ordered) % 2 == 1:
        upper_half = ordered[middle + 1:]
    else:
        upper_half = ordered[middle:]
    q1 = median(lower_half)
    q3 = median(upper_half)
    iqr = q3 - q1
    return {"q1": q1, "q3": q3, "iqr": iqr,
            "lower": q1 - factor * iqr, "upper": q3 + factor * iqr}


model = fit_fences(baseline, multiplier)
print("Q1:", model["q1"], "Q3:", model["q3"], "IQR:", model["iqr"])
print("Fences:", model["lower"], "to", model["upper"])
results = []
for value in observations:
    if model["iqr"] == 0:
        flag = None
        print(value, "| Undefined IQR detector: reference IQR is zero; review the baseline.")
    else:
        flag = value < model["lower"] or value > model["upper"]
        print(value, "| Flag:", flag)
    results.append({"value": value, "flag": flag})
print("Fences depend on reference data, multiplier, and quartile convention.")
