"""TL6: exact variable elimination for P(Rain=True | Late evidence).

Same independent-root teaching model as bayesian_network.py.
Traffic is unobserved and summed out first. This file does not condition on Traffic.
Late evidence is True, False, or None; supplied probabilities are not learned here.
Python 3; no extra packages.
"""

p_rain = 0.2
p_traffic = 0.3
late_true = {
    True: {True: 0.9, False: 0.6},
    False: {True: 0.7, False: 0.1},
}
late_evidence = True


def late_given_rain(rain):
    total = 0
    for traffic in [True, False]:
        if traffic:
            traffic_probability = p_traffic
        else:
            traffic_probability = 1 - p_traffic
        total = total + traffic_probability * late_true[rain][traffic]
    return total


late_if_rain = late_given_rain(True)
late_if_no_rain = late_given_rain(False)
print("P(Late=True | Rain=True):", round(late_if_rain, 6))
print("P(Late=True | Rain=False):", round(late_if_no_rain, 6))

if late_evidence is None:
    likelihood_rain = 1
    likelihood_no_rain = 1
else:
    if late_evidence:
        likelihood_rain = late_if_rain
        likelihood_no_rain = late_if_no_rain
    else:
        likelihood_rain = 1 - late_if_rain
        likelihood_no_rain = 1 - late_if_no_rain

rain_weight = p_rain * likelihood_rain
no_rain_weight = (1 - p_rain) * likelihood_no_rain
evidence_mass = rain_weight + no_rain_weight
print("Evidence probability:", round(evidence_mass, 6))
if evidence_mass == 0:
    print("Conditional probability undefined: evidence has zero probability in this model.")
else:
    posterior = rain_weight / evidence_mass
    print("Posterior P(Rain=True | Late evidence):", round(posterior, 6))
print("Summing out Traffic changed the computation, not the model or exact answer.")
