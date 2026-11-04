"""TL1 reference demonstration using fictional delivery times in minutes.

Run with Python 3, or paste the calculation blocks into a prepared notebook.
No additional packages are required. Use a nonempty list of numeric times.
"""

# Estimate a constant prediction from historical observations.
training_times = [20, 25, 30, 25]
total_time = sum(training_times)
number_of_deliveries = len(training_times)
predicted_time = total_time / number_of_deliveries

print("Training total (minutes):", total_time)
print("Training deliveries:", number_of_deliveries)
print("Predicted delivery time (minutes):", predicted_time)

# Evaluate on a separate outcome that did not influence the prediction.
actual_time = 28
signed_error = actual_time - predicted_time
absolute_error = abs(signed_error)

print("Actual delivery time (minutes):", actual_time)
print("Signed error (minutes):", signed_error)
print("Absolute error (minutes):", absolute_error)
