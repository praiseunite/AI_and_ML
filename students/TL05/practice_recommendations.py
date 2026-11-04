"""TL5 guided practice: compare content, collaborative, and hybrid approaches.

Same fictional ratings and features as TL4. All methods exclude Ada's rated books.
Content is normalised to 0-1; CF copies one neighbour's rating, maps it to 0-1,
and displays only ratings > 1. Hybrid blends available signals, displays score > 0.
Missing ratings are absent keys; unavailable signals are None, not a valid zero.
Python 3, no extra packages. Fixed data assumptions match the TL4 examples.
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
content_candidates = []
collaborative_candidates = []
hybrid_candidates = []

if nearest is None:
    print("Neighbor: none with two shared ratings")
else:
    print("Neighbor:", nearest["user"])

for book in books:
    title = book["title"]
    if title not in ratings[target_user]:
        content = content_signal(book["features"], preferences)
        collaborative = None
        predicted_rating = None
        if nearest is not None:
            neighbor_ratings = ratings[nearest["user"]]
            if title in neighbor_ratings:
                predicted_rating = neighbor_ratings[title]
                collaborative = (predicted_rating - 1) / 4
        hybrid_score = blend(content, collaborative, content_weight)
        if content is not None and content > 0:
            content_candidates.append({"title": title, "score": content})
        if predicted_rating is not None and predicted_rating > 1:
            collaborative_candidates.append({"title": title, "score": collaborative,
                                             "rating": predicted_rating})
        if hybrid_score is not None and hybrid_score > 0:
            hybrid_candidates.append({"title": title, "score": hybrid_score})

print("\nCONTENT - normalised match")
content_ranked = sorted(content_candidates, key=get_score, reverse=True)
if len(content_ranked) == 0:
    print("No positive content matches")
for candidate in content_ranked[:3]:
    print(candidate["title"], "| content signal:", round(candidate["score"], 3))

print("\nCOLLABORATIVE - one neighbor")
collaborative_ranked = sorted(collaborative_candidates, key=get_score, reverse=True)
if len(collaborative_ranked) == 0:
    print("No eligible collaborative matches")
for candidate in collaborative_ranked[:3]:
    print(candidate["title"], "| predicted rating:", candidate["rating"],
          "| CF signal:", round(candidate["score"], 3))

print("\nHYBRID - blend with missing-source fallbacks")
hybrid_ranked = sorted(hybrid_candidates, key=get_score, reverse=True)
if len(hybrid_ranked) == 0:
    print("No positive hybrid matches")
for candidate in hybrid_ranked[:3]:
    print(candidate["title"], "| hybrid score:", round(candidate["score"], 3))
print("Scores implement our rules; independent responses are needed to test usefulness.")
