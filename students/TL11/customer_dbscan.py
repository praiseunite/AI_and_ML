"""TL11: actual DBSCAN on nine fictional monthly customer summaries.

Features: visits/month and spend/month in fictional currency units.
Preset distance units: one visit and 100 spend units. No outcome labels.
Neighbourhood includes self; distance <= eps; min_points counts observations.
None=unvisited, -1=noise, 0,1,...=arbitrary cluster IDs.
Python 3, built-ins only. This is not a business decision system.
"""

customers = [
    {"name": "A", "vector": [1, 100]}, {"name": "B", "vector": [2, 100]},
    {"name": "C", "vector": [1, 200]}, {"name": "D", "vector": [2, 200]},
    {"name": "E", "vector": [7, 700]}, {"name": "F", "vector": [8, 700]},
    {"name": "G", "vector": [7, 800]}, {"name": "H", "vector": [8, 800]},
    {"name": "I", "vector": [4, 400]},
]
spend_unit = 100
eps = 1
min_points = 3


def scale_customers(records, spend_divisor):
    return [[row["vector"][0], row["vector"][1] / spend_divisor] for row in records]


def neighbours(points, index, radius):
    found = []
    query = points[index]
    for other in range(len(points)):
        point = points[other]
        distance = ((query[0] - point[0]) ** 2 + (query[1] - point[1]) ** 2) ** 0.5
        if distance <= radius:
            found.append(other)
    return found


def dbscan(points, radius, minimum):
    neighbourhoods = [neighbours(points, i, radius) for i in range(len(points))]
    labels = [None] * len(points)
    cluster = 0
    for index in range(len(points)):
        if labels[index] is not None:
            continue
        if len(neighbourhoods[index]) < minimum:
            labels[index] = -1
            continue
        labels[index] = cluster
        queue = neighbourhoods[index].copy()
        cursor = 0
        while cursor < len(queue):
            current = queue[cursor]
            cursor = cursor + 1
            if labels[current] == -1:
                labels[current] = cluster  # Earlier noise can become a border point.
            if labels[current] is not None:
                continue
            labels[current] = cluster
            if len(neighbourhoods[current]) >= minimum:
                for neighbour in neighbourhoods[current]:
                    if neighbour not in queue:
                        queue.append(neighbour)
        cluster = cluster + 1
    roles = []
    for i in range(len(points)):
        if len(neighbourhoods[i]) >= minimum:
            roles.append("core")
        elif labels[i] == -1:
            roles.append("noise")
        else:
            roles.append("border")
    return {"labels": labels, "roles": roles, "neighbourhoods": neighbourhoods,
            "cluster_count": cluster}


points = scale_customers(customers, spend_unit)
result = dbscan(points, eps, min_points)
for i in range(len(customers)):
    print(customers[i]["name"], points[i], "neighbours:", result["neighbourhoods"][i],
          "role:", result["roles"][i], "cluster:", result["labels"][i])
print("Clusters:", result["cluster_count"], "Noise:", result["labels"].count(-1))
print("IDs are arbitrary. A noise label is not an attack or a low-value customer.")
