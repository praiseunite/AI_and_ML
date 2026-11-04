"""TL7: compare expected losses for two fictional classroom actions.

Same supplied model as medical_reasoning.py; no patient data or treatments.
'Request review' and 'Routine path' are simulation labels, not clinical advice.
Correct choices have zero loss in this deliberately simplified matrix.
Costs are finite positive, unitless teaching assumptions in a common scale.
Python 3; no extra packages. States/probabilities must be valid as in the core file.
"""

p_condition = 0.05
symptom_true = {True: 0.8, False: 0.2}
test_positive = {True: 0.9, False: 0.1}
symptom_evidence = True
test_evidence = True
miss_cost = 20
unnecessary_review_cost = 2


def likelihood(observation, probability_true):
    if observation is None:
        return 1
    if observation:
        return probability_true
    return 1 - probability_true


condition_weight = (p_condition * likelihood(symptom_evidence, symptom_true[True])
                    * likelihood(test_evidence, test_positive[True]))
no_condition_weight = ((1 - p_condition) * likelihood(symptom_evidence, symptom_true[False])
                       * likelihood(test_evidence, test_positive[False]))
evidence_mass = condition_weight + no_condition_weight
posterior = None
policy = "No modeled choice: evidence impossible"
if evidence_mass == 0:
    print("Undefined posterior: no loss-based choice can be calculated.")
else:
    posterior = condition_weight / evidence_mass
    review_loss = (1 - posterior) * unnecessary_review_cost
    routine_loss = posterior * miss_cost
    # Scaling both costs preserves the ratio and avoids overflowing their sum.
    cost_scale = max(miss_cost, unnecessary_review_cost)
    threshold = ((unnecessary_review_cost / cost_scale)
                 / (miss_cost / cost_scale + unnecessary_review_cost / cost_scale))
    if review_loss < routine_loss:
        policy = "Request review"
    elif routine_loss < review_loss:
        policy = "Routine path"
    else:
        policy = "Equal modeled loss: human review"
    print("Posterior:", round(posterior, 6))
    print("Review expected loss:", round(review_loss, 6))
    print("Routine expected loss:", round(routine_loss, 6))
    print("Equal-loss threshold:", round(threshold, 6))
print("Classroom policy:", policy)
print("Changing costs changes policy, not the posterior. No clinical decision is made here.")
