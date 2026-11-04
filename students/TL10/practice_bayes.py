"""TL10 guided consolidation: exact Rain inference and a fictional route policy.

Same Rain -> Late <- Traffic model as TL6; independent roots, supplied CPTs.
Evidence is True, False or None. Costs are finite positive classroom units.
Enumeration and elimination compute the same query, including Traffic evidence.
Python 3, built-ins only. No real routing decision or model training occurs.
"""

p_rain = 0.2
p_traffic = 0.3
late_true = {True: {True: 0.9, False: 0.6}, False: {True: 0.7, False: 0.1}}
late_evidence = True
traffic_evidence = None
miss_cost = 10
unnecessary_check_cost = 2


def state_probability(state, probability_true):
    if state:
        return probability_true
    return 1 - probability_true


def infer(late_observed, traffic_observed):
    evidence_mass = 0
    rain_mass = 0
    worlds = []
    for rain in [True, False]:
        for traffic in [True, False]:
            for late in [True, False]:
                weight = (state_probability(rain, p_rain)
                          * state_probability(traffic, p_traffic)
                          * state_probability(late, late_true[rain][traffic]))
                matches = ((late_observed is None or late == late_observed)
                           and (traffic_observed is None or traffic == traffic_observed))
                worlds.append({"rain": rain, "traffic": traffic, "late": late,
                               "weight": weight, "matches": matches})
                if matches:
                    evidence_mass = evidence_mass + weight
                    if rain:
                        rain_mass = rain_mass + weight
    posterior = None
    if evidence_mass != 0:
        posterior = rain_mass / evidence_mass
    return {"rain_mass": rain_mass, "evidence_mass": evidence_mass,
            "posterior": posterior, "worlds": worlds}


def eliminate(late_observed, traffic_observed):
    weights = []
    for rain in [True, False]:
        likelihood = 0
        for traffic in [True, False]:
            if traffic_observed is None or traffic == traffic_observed:
                if late_observed is None:
                    late_factor = 1
                else:
                    late_factor = state_probability(late_observed, late_true[rain][traffic])
                likelihood = likelihood + state_probability(traffic, p_traffic) * late_factor
        weights.append(state_probability(rain, p_rain) * likelihood)
    total = sum(weights)
    if total == 0:
        return None
    return weights[0] / total


def policy(posterior, miss, check):
    if posterior is None:
        return {"check_loss": None, "routine_loss": None, "choice": "Undefined: no conditional probability"}
    check_loss = (1 - posterior) * check
    routine_loss = posterior * miss
    if check_loss < routine_loss:
        choice = "Check route"
    elif routine_loss < check_loss:
        choice = "Routine route"
    else:
        choice = "Equal modeled loss: review"
    return {"check_loss": check_loss, "routine_loss": routine_loss, "choice": choice}


result = infer(late_evidence, traffic_evidence)
eliminated = eliminate(late_evidence, traffic_evidence)
decision = policy(result["posterior"], miss_cost, unnecessary_check_cost)
print("Evidence: Late =", late_evidence, "Traffic =", traffic_evidence)
for world in result["worlds"]:
    if world["matches"]:
        print(world)
print("Rain-and-evidence:", result["rain_mass"], "Evidence:", result["evidence_mass"])
print("Enumeration posterior:", result["posterior"], "Elimination posterior:", eliminated)
print("Classroom losses/policy:", decision)
print("Exact inference follows assumptions; costs choose a fictional policy, not a new posterior.")
