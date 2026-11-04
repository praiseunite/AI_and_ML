"""TL12: DBSCAN feature/radius comparison on two aligned fictional months.

Same nine IDs, independently measured periods. Preset feature units, no labels.
Pair-set Jaccard excludes noise and is invariant to cluster ID renaming.
Stability is descriptive, not accuracy or business value. Built-ins only.
"""
customers = [{"name":name,"vector":vector} for name,vector in zip(
    "ABCDEFGHI", [[1,100],[2,100],[1,200],[2,200],[7,700],[8,700],[7,800],[8,800],[4,400]])]
later_customers = [{"name":name,"vector":vector} for name,vector in zip(
    "ABCDEFGHI", [[1,120],[2,90],[1,190],[2,210],[7,710],[8,690],[7,790],[8,810],[4,420]])]
feature_choice = "visits_spend"
spend_unit = 100
min_points = 3
chosen_eps = 1.1
radius_grid = [0.9, 1, 1.1, 1.5, 3, 4.5]


def represent(records, choice, unit):
    points = []
    for row in records:
        visits, spend = row["vector"]
        if choice == "visits_only":
            point = [visits]
        elif choice == "duplicate_spend":
            point = [visits, spend / unit, spend / unit]
        else:
            point = [visits, spend / unit]
        points.append(point)
    return points


def dbscan(points, radius, minimum):
    neighbourhoods = []
    for query in points:
        found = []
        for j in range(len(points)):
            squared = sum((query[d] - points[j][d]) ** 2 for d in range(len(query)))
            if squared ** 0.5 <= radius:
                found.append(j)
        neighbourhoods.append(found)
    labels = [None] * len(points)
    cluster = 0
    for i in range(len(points)):
        if labels[i] is not None:
            continue
        if len(neighbourhoods[i]) < minimum:
            labels[i] = -1
            continue
        labels[i] = cluster
        queue = neighbourhoods[i].copy()
        cursor = 0
        while cursor < len(queue):
            current = queue[cursor]
            cursor += 1
            if labels[current] == -1:
                labels[current] = cluster
            if labels[current] is not None:
                continue
            labels[current] = cluster
            if len(neighbourhoods[current]) >= minimum:
                for neighbour in neighbourhoods[current]:
                    if neighbour not in queue:
                        queue.append(neighbour)
        cluster += 1
    roles = ["core" if len(neighbourhoods[i]) >= minimum else
             "noise" if labels[i] == -1 else "border" for i in range(len(points))]
    return {"labels":labels,"roles":roles,"cluster_count":cluster}


def co_pairs(labels):
    pairs = set()
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            if labels[i] != -1 and labels[i] == labels[j]:
                pairs.add((i,j))
    return pairs


def pair_jaccard(first, second):
    if len(first) != len(second):
        raise ValueError("Periods must contain the same aligned customers.")
    a, b = co_pairs(first), co_pairs(second)
    union = a | b
    if len(union) == 0:
        return None
    return len(a & b) / len(union)


def coverage(labels):
    if len(labels) == 0:
        return None
    return sum(label != -1 for label in labels) / len(labels)


def profiles(records, labels):
    rows = []
    for cluster in sorted(set(labels) - {-1}):
        members = [records[i] for i in range(len(records)) if labels[i] == cluster]
        rows.append({"cluster":cluster,"names":[row["name"] for row in members],
                     "count":len(members),"mean_visits":sum(row["vector"][0] for row in members)/len(members),
                     "mean_spend":sum(row["vector"][1] for row in members)/len(members)})
    return rows


def compare(first_records, second_records, choice, unit, radius, minimum):
    if [row["name"] for row in first_records] != [row["name"] for row in second_records]:
        raise ValueError("Align the same customer IDs before comparing pairs.")
    first = dbscan(represent(first_records,choice,unit),radius,minimum)
    second = dbscan(represent(second_records,choice,unit),radius,minimum)
    return {"first":first,"second":second,"coverage_first":coverage(first["labels"]),
            "coverage_second":coverage(second["labels"]),
            "pair_jaccard":pair_jaccard(first["labels"],second["labels"]),
            "profiles_first":profiles(first_records,first["labels"]),
            "profiles_second":profiles(second_records,second["labels"])}


for radius in radius_grid:
    result = compare(customers,later_customers,feature_choice,spend_unit,radius,min_points)
    print("eps",radius,"clusters",result["first"]["cluster_count"],result["second"]["cluster_count"],
          "coverage",result["coverage_first"],result["coverage_second"],"pair Jaccard",result["pair_jaccard"])
chosen = compare(customers,later_customers,feature_choice,spend_unit,chosen_eps,min_points)
print("Chosen setting profiles, month 1:",chosen["profiles_first"])
print("Chosen setting profiles, month 2:",chosen["profiles_second"])
print("Noise is excluded from co-cluster pairs and group means; inspect its records separately.")
