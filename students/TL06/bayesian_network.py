"""TL6: exact enumeration in a fictional Rain -> Late <- Traffic network.

Rain and Traffic are independent roots in this teaching model.
All states are True/False; all probabilities are between 0 and 1.
Evidence uses True, False, or None (unobserved). Query: P(Rain=True | evidence).
These supplied probabilities are assumptions, not parameters learned here.
Python 3; no extra packages. This is not a weather forecasting service.
"""

p_rain = 0.2
p_traffic = 0.3
late_true = {
    True: {True: 0.9, False: 0.6},
    False: {True: 0.7, False: 0.1},
}
late_evidence = True
traffic_evidence = None


def state_probability(state, probability_true):
    if state:
        return probability_true
    return 1 - probability_true


def joint_probability(rain, traffic, late):
    rain_probability = state_probability(rain, p_rain)
    traffic_probability = state_probability(traffic, p_traffic)
    late_probability = state_probability(late, late_true[rain][traffic])
    return rain_probability * traffic_probability * late_probability


evidence_mass = 0
rain_mass = 0
worlds = []
for rain in [True, False]:
    for traffic in [True, False]:
        for late in [True, False]:
            probability = joint_probability(rain, traffic, late)
            matches = True
            if late_evidence is not None and late != late_evidence:
                matches = False
            if traffic_evidence is not None and traffic != traffic_evidence:
                matches = False
            worlds.append({"rain": rain, "traffic": traffic, "late": late,
                           "probability": probability, "matches": matches})
            if matches:
                evidence_mass = evidence_mass + probability
                if rain:
                    rain_mass = rain_mass + probability

print("Prior P(Rain=True):", p_rain)
print("Evidence: Late =", late_evidence, "Traffic =", traffic_evidence)
print("Matching worlds:")
for world in worlds:
    if world["matches"]:
        print("Rain:", world["rain"], "Traffic:", world["traffic"],
              "Late:", world["late"], "| joint:", round(world["probability"], 6))
print("Evidence probability:", round(evidence_mass, 6))
print("Rain and evidence probability:", round(rain_mass, 6))
if evidence_mass == 0:
    print("Conditional probability undefined: evidence has zero probability in this model.")
else:
    posterior = rain_mass / evidence_mass
    print("Posterior P(Rain=True | evidence):", round(posterior, 6))
print("Inference uses the supplied model; it does not prove the graph or probabilities are correct.")
