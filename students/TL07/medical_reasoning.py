"""TL7: exact Bayesian reasoning in a fictional Condition -> Symptom/Test model.

Symptom and Test are independent GIVEN Condition in this teaching model.
All probabilities below are supplied assumptions, not learned clinical estimates.
Evidence: True = present/positive, False = absent/negative, None = unobserved.
Use valid decimal probabilities 0..1 and these three evidence states.
Python 3; no extra packages. Educational example, not a clinical diagnosis tool.
"""

p_condition = 0.05
symptom_true = {True: 0.8, False: 0.2}
test_positive = {True: 0.9, False: 0.1}
symptom_evidence = True
test_evidence = True


def likelihood(observation, probability_true):
    if observation is None:
        return 1
    if observation:
        return probability_true
    return 1 - probability_true


likelihood_condition = (likelihood(symptom_evidence, symptom_true[True])
                        * likelihood(test_evidence, test_positive[True]))
likelihood_no_condition = (likelihood(symptom_evidence, symptom_true[False])
                           * likelihood(test_evidence, test_positive[False]))
condition_weight = p_condition * likelihood_condition
no_condition_weight = (1 - p_condition) * likelihood_no_condition
evidence_mass = condition_weight + no_condition_weight
posterior = None

print("Prior P(Condition=True):", p_condition)
print("Evidence: Symptom =", symptom_evidence, "Test =", test_evidence)
print("Evidence likelihood if Condition=True:", round(likelihood_condition, 6))
print("Evidence likelihood if Condition=False:", round(likelihood_no_condition, 6))
print("Condition-and-evidence weight:", condition_weight)
print("No-condition-and-evidence weight:", no_condition_weight)
print("Evidence probability:", evidence_mass)
if evidence_mass == 0:
    print("Undefined posterior: evidence has zero probability under this model.")
else:
    posterior = condition_weight / evidence_mass
    print("Posterior P(Condition=True | evidence):", round(posterior, 6))
print("These assumptions and observations require validation; inference is not training.")
