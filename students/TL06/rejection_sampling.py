"""TL6 guided extension: approximate the same query by rejection sampling.

Generate worlds from the supplied independent-root model, retain matching evidence,
and count Rain=True among retained worlds. Seed gives a repeatable teaching run.
Counts estimate probabilities; no accepted samples does not prove impossible evidence.
Use sample_count as a positive integer; states/evidence match bayesian_network.py.
Python 3; standard-library random only. No extra packages.
"""

import random

p_rain = 0.2
p_traffic = 0.3
late_true = {
    True: {True: 0.9, False: 0.6},
    False: {True: 0.7, False: 0.1},
}
late_evidence = True
traffic_evidence = None
sample_count = 10000
generator = random.Random(7)
accepted = 0
accepted_rain = 0

for sample in range(sample_count):
    rain = generator.random() < p_rain
    traffic = generator.random() < p_traffic
    late = generator.random() < late_true[rain][traffic]
    matches = True
    if late_evidence is not None and late != late_evidence:
        matches = False
    if traffic_evidence is not None and traffic != traffic_evidence:
        matches = False
    if matches:
        accepted = accepted + 1
        if rain:
            accepted_rain = accepted_rain + 1

print("Generated samples:", sample_count)
print("Accepted samples:", accepted)
print("Accepted Rain=True samples:", accepted_rain)
if accepted == 0:
    print("No accepted samples: cannot estimate this conditional probability from this run.")
    print("Check the exact model; finite sampling alone cannot prove evidence impossible.")
else:
    estimate = accepted_rain / accepted
    print("Estimated P(Rain=True | evidence):", round(estimate, 6))
print("Sampling error and model error are different. A fixed seed is not a quality test.")
