"""TL4: a one-neighbour memory-based collaborative recommender.

Fictional ratings are 1 (low) to 5 (high). Missing keys mean not rated.
Require two shared ratings; exclude the target's rated items and rating 1.
Use Python 3. No third-party packages are required.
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


def get_rating(candidate):
    return candidate["rating"]


ratings = {
    "Ada": {"Python Basics": 5, "AI Concepts": 4},
    "Bola": {"Python Basics": 5, "AI Concepts": 4,
             "Python for AI": 5, "Web Design": 2, "Python Practice": 4},
    "Chidi": {"Python Basics": 4, "AI Concepts": 4,
              "Python for AI": 4, "Web Design": 1, "Python Practice": 5},
    "Dara": {"Python Basics": 1, "AI Concepts": 2,
             "Python for AI": 2, "Web Design": 5, "Python Practice": 1},
}
target_user = "Ada"
nearest = choose_neighbor(target_user, ratings)
candidates = []

if nearest is None:
    print("No neighbor with two shared ratings.")
else:
    print("Neighbor:", nearest["user"])
    neighbor_ratings = ratings[nearest["user"]]
    for title in neighbor_ratings:
        if title not in ratings[target_user] and neighbor_ratings[title] > 1:
            candidates.append({"title": title, "rating": neighbor_ratings[title]})
    ranked = sorted(candidates, key=get_rating, reverse=True)
    if len(ranked) == 0:
        print("No eligible unrated items from this neighbor.")
    for candidate in ranked[:3]:
        print(candidate["title"], "| predicted rating:", candidate["rating"])
