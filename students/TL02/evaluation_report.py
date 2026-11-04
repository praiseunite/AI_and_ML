"""TL2: evaluate a mean baseline on separate fictional outcomes.

Run using Python 3. No third-party packages are required.
Use nonempty numeric training and test lists, with times in minutes.
"""


def mean_time(times):
    total = sum(times)
    count = len(times)
    return total / count


training_times = [20, 25, 30, 25]
predicted_time = mean_time(training_times)
print("Prediction:", predicted_time)

test_times = [22, 28, 35]
total_error = 0
review_threshold = 5

for actual_time in test_times:
    error = abs(actual_time - predicted_time)
    total_error = total_error + error
    print("Actual:", actual_time, "Error:", error)
    if error > review_threshold:
        print("Review this case")

mean_absolute_error = total_error / len(test_times)
print("Mean absolute error:", round(mean_absolute_error, 2))
