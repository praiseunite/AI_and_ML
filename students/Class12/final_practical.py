"""Final practical: recommendation, Bayesian decision, and flow novelty."""
import math


# --- Case 1: Content-based recommendation ---
weights = [2, 1, 3]
items = [
    {"name": "Intro Script", "features": [1, 1, 0], "completed": False},
    {"name": "Python Lab", "features": [0, 1, 1], "completed": False},
    {"name": "Quick Tips", "features": [1, 0, 1], "completed": False},
    {"name": "Already Done", "features": [1, 1, 1], "completed": True},
]


def recommend(catalog, prefs):
    scored = []
    for item in catalog:
        if item["completed"]:
            continue
        score = sum(w * x for w, x in zip(prefs, item["features"]))
        scored.append((score, item["name"]))
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return scored


# --- Case 2: Bayesian decision ---
prior_fault = 0.10
p_alert_given_fault = 0.80
p_alert_given_ok = 0.10
inspect_false_cost = 2.0
miss_fault_cost = 10.0


def bayesian_decision(prior, p_true, p_false, inspect_cost, miss_cost):
    w_fault = prior * p_true
    w_ok = (1.0 - prior) * p_false
    evidence = w_fault + w_ok
    post_fault = w_fault / evidence
    post_ok = w_ok / evidence
    loss_inspect = inspect_cost * post_ok
    loss_ignore = miss_cost * post_fault
    action = "Inspect" if loss_inspect <= loss_ignore else "Ignore"
    return post_fault, loss_inspect, loss_ignore, action


# --- Case 3: ML-based flow novelty detection ---
reference_scaled = [
    ("N1", [0.0, 0.0]),
    ("N2", [1.0, 0.0]),
    ("N3", [0.0, 1.0]),
    ("N4", [1.0, 1.0]),
]
rate_min, rate_range = 10.0, 10.0
size_min, size_range = 100.0, 200.0
duration_s, packets, total_bytes = 10.0, 150, 30000
novelty_threshold = 0.75


def check_flow_novelty(duration, pkt_count, byte_count, threshold):
    rate = pkt_count / duration
    size = byte_count / pkt_count
    scaled = [(rate - rate_min) / rate_range, (size - size_min) / size_range]
    distances = [
        (math.hypot(scaled[0] - ref[0], scaled[1] - ref[1]), name)
        for name, ref in reference_scaled
    ]
    nearest_dist, nearest_name = min(distances, key=lambda pair: pair[0])
    flagged = nearest_dist > threshold
    return (rate, size), scaled, nearest_name, nearest_dist, flagged


if __name__ == "__main__":
    ranked = recommend(items, weights)
    print("Case 1 — Recommendations:", ranked)

    post, l_insp, l_ign, action = bayesian_decision(
        prior_fault, p_alert_given_fault, p_alert_given_ok,
        inspect_false_cost, miss_fault_cost,
    )
    print(
        f"Case 2 — Posterior: {post:.6f} | "
        f"Loss(Inspect)={l_insp:.6f}, Loss(Ignore)={l_ign:.6f} -> {action}"
    )

    raw, scaled, nearest, dist, flagged = check_flow_novelty(
        duration_s, packets, total_bytes, novelty_threshold
    )
    print(
        f"Case 3 — Raw: {raw} | Scaled: [{scaled[0]:.6f}, {scaled[1]:.6f}] | "
        f"Nearest: {nearest} ({dist:.6f}) -> {'Flag' if flagged else 'No flag'}"
    )
