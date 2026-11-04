"""TL5 individual challenge STARTER — intentionally unfinished.

Fictional resources. Feature order: Python, AI, Projects. Python 3; no packages.
Fill the two TODOs before expecting recommendations. Running the unchanged file
prints a reminder. The independent task's answers are not supplied in this file.
"""


def content_score(features, preferences):
    # TODO 1: replace None with the sum of three feature * preference products.
    return None


def get_score(candidate):
    return candidate["score"]


resources = [
    {"title": "Python Starter", "features": [1, 0, 1]},
    {"title": "AI Explained", "features": [0, 1, 0]},
    {"title": "Build with Python", "features": [1, 0, 1]},
    {"title": "Creative Web", "features": [0, 0, 1]},
    {"title": "Applied AI", "features": [1, 1, 1]},
]
# TODO 2: replace None with the three preference weights in the lesson task.
preferences = None
already_read = "Python Starter"
candidates = []

if preferences is None:
    print("Starter is unfinished: set the three preference weights first.")
else:
    for resource in resources:
        score = content_score(resource["features"], preferences)
        if score is None:
            print("Starter is unfinished: complete content_score before ranking.")
        else:
            if resource["title"] != already_read and score > 0:
                candidates.append({"title": resource["title"], "score": score})
    ranked = sorted(candidates, key=get_score, reverse=True)
    if len(ranked) == 0:
        print("No positive unread candidates. Check the TODOs and the profile.")
    for candidate in ranked[:3]:
        print(candidate["title"], "| match score:", candidate["score"])
