"""TL11 independent starter: replace THREE None assignments and retest.

Coordinates are already scaled: [visits, spend/100]. Include the query itself.
This audits local core status, NOT full DBSCAN cluster/border/noise assignments.
The untouched starter intentionally prints an unfinished notice.
"""
points = [[1,1], [2,1], [1,2], [2,2], [7,7], [8,7], [7,8], [8,8], [4,4]]
eps = 1
min_points = 3


def audit(data, radius, minimum):
    rows = []
    for index in range(len(data)):
        count = 0
        query = data[index]
        for point in data:
            distance = None  # TODO 1: Euclidean distance in this scaled space.
            if distance is None:
                print("Starter unfinished: complete distance.")
                return None
            inside = None  # TODO 2: inclusive neighbourhood boundary.
            if inside is None:
                print("Starter unfinished: complete the radius comparison.")
                return None
            if inside:
                count = count + 1
        core = None  # TODO 3: enough observations, including self?
        if core is None:
            print("Starter unfinished: complete the core comparison.")
            return None
        rows.append({"index": index, "neighbour_count": count, "core": core})
    return rows


result = audit(points, eps, min_points)
if result is not None:
    for row in result:
        print(row)
    print("Non-core alone does not tell you border versus noise; full density expansion is needed.")
