"""TL4: blend a content score with a one-neighbour collaborative signal.

Each standalone run uses fictional data and requires no third-party packages.
Features are Python, AI, Projects; preferences are nonnegative and not all zero
unless demonstrating missing content evidence. Content weight is between 0 and 1.
When one source is unavailable, use the other. None is different from score zero.
"""


def user_similarity(first, second):
    total_difference = 0
    common_count = 0
    for title in first:
        if title in second:
            total_difference = total_difference + abs(first[title] - second[title])
            common_count = common_count + 1
    if common_count < 2:
        return 0
    mean_difference = total_difference / common_count
    return 1 / (1 + mean_difference)


def choose_neighbor(target_user, ratings):
    best = None
    best_similarity = 0
    for user in ratings:
        if user != target_user:
            similarity = user_similarity(ratings[target_user], ratings[user])
            if similarity > best_similarity:
                best = {"user": user, "similarity": similarity}
                best_similarity = similarity
    return best


def content_signal(features, preferences):
    weight_total = sum(preferences)
    if weight_total == 0:
        return None
    weighted_match = (features[0] * preferences[0]
                      + features[1] * preferences[1]
                      + features[2] * preferences[2])
    return weighted_match / weight_total


def blend(content, collaborative, content_weight):
    if content is None:
        return collaborative
    if collaborative is None:
        return content
    return content_weight * content + (1 - content_weight) * collaborative


def get_score(candidate):
    return candidate["score"]


ratings = {
    "Ada": {"Python Basics": 5, "AI Concepts": 4},
    "Bola": {"Python Basics": 5, "AI Concepts": 4,
             "Python for AI": 5, "Web Design": 2, "Python Practice": 4},
    "Chidi": {"Python Basics": 4, "AI Concepts": 4,
              "Python for AI": 4, "Web Design": 1, "Python Practice": 5},
    "Dara": {"Python Basics": 1, "AI Concepts": 2,
             "Python for AI": 2, "Web Design": 5, "Python Practice": 1},
}
books = [
    {"title": "Python Basics", "features": [1, 0, 1]},
    {"title": "AI Concepts", "features": [0, 1, 0]},
    {"title": "Python for AI", "features": [1, 1, 1]},
    {"title": "Web Design", "features": [0, 0, 1]},
    {"title": "Python Practice", "features": [1, 0, 0]},
]
target_user = "Ada"
preferences = [2, 1, 0]
content_weight = 0.5
nearest = choose_neighbor(target_user, ratings)
candidates = []

for book in books:
    title = book["title"]
    if title not in ratings[target_user]:
        content = content_signal(book["features"], preferences)
        collaborative = None
        if nearest is not None:
            neighbor_ratings = ratings[nearest["user"]]
            if title in neighbor_ratings:
                collaborative = (neighbor_ratings[title] - 1) / 4
        score = blend(content, collaborative, content_weight)
        if score is not None and score > 0:
            candidates.append({"title": title, "score": score})

ranked = sorted(candidates, key=get_score, reverse=True)
if len(ranked) == 0:
    print("No positive personalized matches; add ratings or preferences.")
else:
    for candidate in ranked[:3]:
        print(candidate["title"], "| hybrid score:", round(candidate["score"], 3))
