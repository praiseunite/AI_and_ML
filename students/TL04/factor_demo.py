"""Optional TL4 demonstration: learn a one-factor ratings model.

This actually updates factors from observed ratings. It is a small educational
matrix-factorization experiment, not a production or validated recommender.
Missing entries (None) are excluded from training and reported training loss.
The updates optimise observed half-squared errors; MSE is reported for comparison.
"""


def observed_mse(observations, user_factors, item_factors):
    total = 0
    count = 0
    for user in range(len(observations)):
        for item in range(len(observations[user])):
            rating = observations[user][item]
            if rating is not None:
                error = rating - user_factors[user] * item_factors[item]
                total = total + error * error
                count = count + 1
    return total / count


# Rows: Ada, Bola, Chidi, Dara. Columns: Python Basics, AI Concepts, Python for AI.
observations = [
    [5.0, 4.0, None],
    [5.0, 4.0, 5.0],
    [4.0, 4.0, 4.0],
    [1.0, 2.0, 2.0],
]
user_factors = [1.0, 1.0, 1.0, 1.0]
item_factors = [1.0, 1.0, 1.0]
learning_rate = 0.01
print("Initial observed MSE:", round(observed_mse(observations, user_factors, item_factors), 3))

for epoch in range(1000):
    for user in range(len(observations)):
        for item in range(len(observations[user])):
            rating = observations[user][item]
            if rating is not None:
                prediction = user_factors[user] * item_factors[item]
                error = rating - prediction
                old_user_factor = user_factors[user]
                user_factors[user] = old_user_factor + learning_rate * error * item_factors[item]
                item_factors[item] = item_factors[item] + learning_rate * error * old_user_factor

print("Final observed MSE:", round(observed_mse(observations, user_factors, item_factors), 3))
print("Ada / Python for AI prediction:", round(user_factors[0] * item_factors[2], 3))
print("Training loss is not an independent test of recommendation quality.")
