"""TL3: a transparent content-based recommender using fictional books.

Run using Python 3. No third-party packages are required.
All feature/profile lists have three aligned positions: Python, AI, Projects.
Features are binary, preferences are nonnegative, and titles are unique here.
This prototype uses explicit preferences; it does not train a preference model.
"""


def content_score(features, preferences):
    python_part = features[0] * preferences[0]
    ai_part = features[1] * preferences[1]
    projects_part = features[2] * preferences[2]
    return python_part + ai_part + projects_part


def get_score(candidate):
    return candidate["score"]


books = [
    {"title": "Python Basics", "features": [1, 0, 1]},
    {"title": "AI Concepts", "features": [0, 1, 0]},
    {"title": "Python for AI", "features": [1, 1, 1]},
    {"title": "Web Design", "features": [0, 0, 1]},
    {"title": "Python Practice", "features": [1, 0, 0]},
]
preferences = [2, 1, 0]
already_read = "Python Basics"
candidates = []

for book in books:
    score = content_score(book["features"], preferences)
    if book["title"] != already_read and score > 0:
        candidates.append({"title": book["title"], "score": score})

ranked = sorted(candidates, key=get_score, reverse=True)
if len(ranked) == 0:
    print("No matching unread books for this profile.")
else:
    for candidate in ranked[:3]:
        print(candidate["title"], "| score:", candidate["score"])
