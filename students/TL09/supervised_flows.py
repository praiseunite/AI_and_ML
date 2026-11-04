"""TL9 guided supervised 1-nearest-neighbour classifier.

Retain labelled training exemplars; fit scale using that training set only.
The nearest training label is the prediction, even for distant queries.
Distance is not an attack probability. Ties retain the first training row.
Positive duration/packets and varying fitted axes are required.
Finite fictional inputs; Python 3, built-ins only. No live network operations.
"""

training_flows = [
    {"name": "T1", "duration": 10, "packets": 100, "bytes": 10000, "attack": False},
    {"name": "T2", "duration": 10, "packets": 200, "bytes": 20000, "attack": False},
    {"name": "T3", "duration": 10, "packets": 100, "bytes": 30000, "attack": False},
    {"name": "T4", "duration": 10, "packets": 200, "bytes": 60000, "attack": False},
    {"name": "T5", "duration": 10, "packets": 400, "bytes": 40000, "attack": True},
    {"name": "T6", "duration": 10, "packets": 200, "bytes": 100000, "attack": True},
]
query = {"duration": 10, "packets": 150, "bytes": 30000}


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


def nearest_label(vector, training):
    best = None
    for row in training:
        difference_rate = vector[0] - row["vector"][0]
        difference_size = vector[1] - row["vector"][1]
        distance = (difference_rate ** 2 + difference_size ** 2) ** 0.5
        if best is None or distance < best["distance"]:
            best = {"name": row["name"], "distance": distance, "attack": row["attack"]}
    return best


training_vectors = []
for flow in training_flows:
    training_vectors.append(flow_features(flow))
model = None
if None not in training_vectors:
    model = fit_scale(training_vectors)
features = flow_features(query)
nearest = None
prediction = None
scaled_query = None
if model is None or features is None:
    print("No classification: unavailable features or undefined training scale.")
else:
    training = []
    for index in range(len(training_flows)):
        row = training_flows[index]
        training.append({"name": row["name"], "attack": row["attack"],
                         "vector": scale_vector(training_vectors[index], model)})
    scaled_query = scale_vector(features, model)
    nearest = nearest_label(scaled_query, training)
    prediction = nearest["attack"]
    print("Query features:", features, "| Scaled:", scaled_query)
    print("Training minimums:", model["minimum"], "ranges:", model["ranges"])
    print("Nearest labelled row:", nearest["name"], "| Distance:", round(nearest["distance"], 6))
    print("Predicted attack label:", prediction)
print("Stored labels drive supervised prediction; held-out actual labels evaluate it.")
