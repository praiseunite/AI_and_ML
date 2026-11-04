"""TL7 guided check: enumerate eight worlds in the same fictional model.

Condition -> Symptom and Condition -> Test, conditionally independent children.
Compare with medical_reasoning.py using identical valid model/evidence settings.
Python 3; no extra packages. Supplied assumptions, not a clinical system.
"""

p_condition = 0.05
symptom_true = {True: 0.8, False: 0.2}
test_positive = {True: 0.9, False: 0.1}
symptom_evidence = True
test_evidence = True


def state_probability(state, probability_true):
    if state:
        return probability_true
    return 1 - probability_true


worlds = []
total_mass = 0
evidence_mass = 0
condition_weight = 0
for condition in [True, False]:
    for symptom in [True, False]:
        for test in [True, False]:
            probability = (state_probability(condition, p_condition)
                           * state_probability(symptom, symptom_true[condition])
                           * state_probability(test, test_positive[condition]))
            total_mass = total_mass + probability
            matches = True
            if symptom_evidence is not None and symptom != symptom_evidence:
                matches = False
            if test_evidence is not None and test != test_evidence:
                matches = False
            worlds.append({"condition": condition, "symptom": symptom, "test": test,
                           "probability": probability, "matches": matches})
            if matches:
                evidence_mass = evidence_mass + probability
                if condition:
                    condition_weight = condition_weight + probability

print("Matching worlds:")
for world in worlds:
    if world["matches"]:
        print(world)
print("All-world probability:", total_mass)
print("Evidence probability:", evidence_mass)
print("Condition-and-evidence weight:", condition_weight)
posterior = None
if evidence_mass == 0:
    print("Undefined posterior: evidence has zero probability under this model.")
else:
    posterior = condition_weight / evidence_mass
    print("Posterior:", round(posterior, 6))
