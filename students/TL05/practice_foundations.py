"""TL5 guided practice: mean prediction, separate outcomes, and review rules.

Fictional delivery times in minutes. Python 3; no extra packages.
Use nonempty numeric lists, times >= 0, and review threshold >= 0.
The review condition is strictly greater than the threshold, not >=.
"""


def mean_time(times):
    return sum(times) / len(times)


training_times = [20, 25, 30, 25]
test_times = [20, 30, 35]
review_threshold = 5
predicted_time = mean_time(training_times)
total_error = 0
review_count = 0

print("Prediction (minutes):", predicted_time)
for actual_time in test_times:
    error = abs(actual_time - predicted_time)
    total_error = total_error + error
    print("Actual:", actual_time, "| absolute error:", error)
    if error > review_threshold:
        review_count = review_count + 1
        print("Review this case")

mean_absolute_error = total_error / len(test_times)
print("MAE (minutes):", round(mean_absolute_error, 3))
print("Cases to review:", review_count)
print("Separate outcomes evaluate the predictor; they did not compute its mean.")
