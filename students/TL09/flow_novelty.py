"""TL9: nearest-normal-neighbour novelty detection on fictional flow records.

Features: packets/second and bytes/packet. Fit min/max ranges on reference only.
Queries can scale outside 0..1; never clip them. Strict distance > threshold flags.
Store normal exemplars: instance-based learning, not an optimised neural model.
Positive duration/packets are needed; missing features or constant fitted axes
give no classification. Use finite valid records and a nonnegative threshold.
Python 3; built-ins only. These records do not capture or inspect a real network.
"""

reference_flows = [
    {"name": "N1", "duration": 10, "packets": 100, "bytes": 10000},
    {"name": "N2", "duration": 10, "packets": 200, "bytes": 20000},
    {"name": "N3", "duration": 10, "packets": 100, "bytes": 30000},
    {"name": "N4", "duration": 10, "packets": 200, "bytes": 60000},
]
query = {"duration": 10, "packets": 150, "bytes": 30000}
threshold = 0.75


def flow_features(flow):
    if flow["duration"] <= 0 or flow["packets"] <= 0:
        return None
    return [flow["packets"] / flow["duration"], flow["bytes"] / flow["packets"]]


def fit_scale(vectors):
    if len(vectors) == 0:
        return None
    rates = []
    sizes = []
    for vector in vectors:
        rates.append(vector[0])
        sizes.append(vector[1])
    minimum = [min(rates), min(sizes)]
    ranges = [max(rates) - min(rates), max(sizes) - min(sizes)]
    if ranges[0] == 0 or ranges[1] == 0:
        return None
    return {"minimum": minimum, "ranges": ranges}


def scale_vector(vector, model):
    return [(vector[0] - model["minimum"][0]) / model["ranges"][0],
            (vector[1] - model["minimum"][1]) / model["ranges"][1]]


def nearest_neighbour(vector, references):
    best = None
    for reference in references:
        difference_rate = vector[0] - reference["vector"][0]
        difference_size = vector[1] - reference["vector"][1]
        distance = (difference_rate ** 2 + difference_size ** 2) ** 0.5
        if best is None or distance < best["distance"]:
            best = {"name": reference["name"], "distance": distance}
    return best


reference_vectors = []
for flow in reference_flows:
    reference_vectors.append(flow_features(flow))
model = None
if None not in reference_vectors:
    model = fit_scale(reference_vectors)
features = flow_features(query)
scaled_query = None
nearest = None
flag = None
if model is None or features is None:
    print("No classification: unavailable features or undefined reference scale.")
else:
    scaled_references = []
    for index in range(len(reference_flows)):
        scaled_references.append({"name": reference_flows[index]["name"],
                                  "vector": scale_vector(reference_vectors[index], model)})
    scaled_query = scale_vector(features, model)
    nearest = nearest_neighbour(scaled_query, scaled_references)
    flag = nearest["distance"] > threshold
    print("Query features [packets/s, bytes/packet]:", features)
    print("Fitted minimums:", model["minimum"], "ranges:", model["ranges"])
    print("Scaled query:", scaled_query)
    print("Nearest usual reference:", nearest["name"])
    print("Distance:", round(nearest["distance"], 6), "| Flag:", flag)
print("A novel flow is not necessarily an attack; context and review determine meaning.")
