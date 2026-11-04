"""TL10 individual starter: complete seven None assignments, then test/explain.

Fictional Rain query given Late=False; Traffic is UNOBSERVED throughout.
The supplied Late likelihoods have already summed out Traffic in the TL6 model.
Costs are unitless classroom assumptions. Python 3, built-ins only.
This starter intentionally prints an unfinished notice until completed.
"""

p_rain = 0.2
late_if_rain = 0.69
late_if_no_rain = 0.28
late_evidence = False
miss_cost = 10
unnecessary_check_cost = 2


def run_case():
    # TODO 1-2: evidence likelihoods for the supplied False observation.
    rain_likelihood = None
    no_rain_likelihood = None
    if rain_likelihood is None or no_rain_likelihood is None:
        print("Starter unfinished: complete the two evidence likelihoods.")
        return None
    # TODO 3-4: multiply each likelihood by its matching prior.
    rain_weight = None
    no_rain_weight = None
    if rain_weight is None or no_rain_weight is None:
        print("Starter unfinished: complete both prior-weighted likelihoods.")
        return None
    evidence_mass = rain_weight + no_rain_weight
    if evidence_mass == 0:
        print("Undefined posterior: evidence has zero probability; no policy calculated.")
        return None
    # TODO 5: normalise only after the guard.
    posterior = None
    if posterior is None:
        print("Starter unfinished: complete the posterior calculation.")
        return None
    # TODO 6-7: use the posterior and supplied costs to compute both losses.
    check_loss = None
    routine_loss = None
    if check_loss is None or routine_loss is None:
        print("Starter unfinished: complete both expected losses.")
        return None
    if check_loss < routine_loss:
        choice = "Check route"
    elif routine_loss < check_loss:
        choice = "Routine route"
    else:
        choice = "Equal modeled loss: review"
    return {"rain_weight": rain_weight, "evidence_mass": evidence_mass, "posterior": posterior,
            "check_loss": check_loss, "routine_loss": routine_loss, "choice": choice}


result = run_case()
if result is not None:
    print(result)
