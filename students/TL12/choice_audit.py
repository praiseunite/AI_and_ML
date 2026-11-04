"""TL12 individual starter: replace THREE None assignments and test.

Same aligned customers, renamed cluster IDs, -1=noise. Noise is not one group.
This audits co-cluster stability and coverage, not clustering accuracy.
"""
before_labels = [0,0,0,0,1,1,1,1,-1]
after_labels = [7,7,7,7,3,3,3,3,-1]


def grouped_pairs(labels):
    pairs = set()
    for i in range(len(labels)):
        for j in range(i+1,len(labels)):
            same_group = None  # TODO 1: same assigned group, excluding noise.
            if same_group is None:
                print("Starter unfinished: complete the same-group condition.")
                return None
            if same_group:
                pairs.add((i,j))
    return pairs


def covered_fraction(labels):
    if len(labels) == 0:
        return None
    assigned = sum(label != -1 for label in labels)
    coverage = None  # TODO 2: assigned fraction of all observations.
    if coverage is None:
        print("Starter unfinished: complete coverage.")
    return coverage


def run_audit(before,after):
    if len(before) != len(after):
        raise ValueError("Use the same aligned customers in both periods.")
    first,second = grouped_pairs(before),grouped_pairs(after)
    if first is None or second is None:
        return None
    union = first | second
    if len(union) == 0:
        agreement = None  # Genuine undefined metric; KEEP this guard.
    else:
        agreement = None  # TODO 3: intersection size divided by union size.
        if agreement is None:
            print("Starter unfinished: complete pair-set Jaccard.")
            return None
    coverage_before,coverage_after = covered_fraction(before),covered_fraction(after)
    if (before and coverage_before is None) or (after and coverage_after is None):
        return None
    return {"pair_jaccard":agreement,"coverage_before":coverage_before,"coverage_after":coverage_after}


result = run_audit(before_labels,after_labels)
if result is not None:
    print(result)
    print("Stable pairs need useful profiles and adequate coverage; IDs themselves are arbitrary.")
