# TL1 student worksheet: From statistics to a first prediction program

Name: ____________________  Date: ____________________

These are supplementary class exercises. They are not reproduced textbook or OnlineVarsity questions.

The expanded HTML lesson is the main class material. It includes the AI scope examples, program-value trace, four guided coding activities (25 minutes), independent work (10 minutes), and debugging (10 minutes). This worksheet supports the same 120-minute lesson.

## Explain AI through a concrete task

Choose a language, vision, prediction, recommendation, or reasoning/planning example. State its input, task, output, benefit, and possible mistake. What might a person specify as a rule, and what might a model learn from examples?

## Trace values before increasing complexity

Predict the output, then execute:

```python
delivery_time = 20
estimated_time = delivery_time + 5
delivery_time = 40
print(estimated_time)
```

Explain why changing one name does or does not recalculate another assignment. Explain how numeric `20` differs from text `"20"`.

## Before we code

A shop recorded these fictional delivery times, in minutes:

| Delivery | Time |
|---|---|
| 1 | 20 |
| 2 | 25 |
| 3 | 30 |
| 4 | 25 |

1. Calculate the total: __________
2. Count the deliveries: __________
3. Calculate the mean: __________
4. Does the mean tell us that every delivery took exactly that long? Explain.
5. What information could help us predict a new delivery more accurately?

## AI, ML, and ordinary calculations

In your own words:

- What is AI?
- What is machine learning?
- Why is adding four numbers not automatically an AI application?
- Give one application of AI, one benefit, and one limitation.

## Build with your teacher

Use a prepared Python editor or notebook. The lesson needs no extra Python packages.

For each step: predict the result, type the code, run it, and explain what changed.

1. Store the number 20 using the name `delivery_time`.
2. Display its value with `print`.
3. Display a text label alongside its value.
4. Store all four historical times in a list called `training_times`.
5. Use `sum` to obtain their total.
6. Use `len` to count them.
7. Divide the total by the count and store the result as `predicted_time`.

Explain these symbols or names:

| Python element | Meaning and purpose |
|---|---|
| `=` | |
| `[...]` | |
| `"..."` | |
| `sum(...)` | |
| `len(...)` | |
| `/` | |
| `print(...)` | |

Why do we use the list's length instead of writing the number 4 as the divisor?

Add a fifth historical delivery time of 40. Recalculate the total, count, and prediction. Explain what would go wrong if the count stayed fixed at 4.

## Evaluate a new prediction

After making your prediction, you discover that a separate delivery took 28 minutes.

1. Store that outcome as `actual_time`.
2. Calculate signed error as actual time minus predicted time.
3. Use `abs` to calculate absolute error.
4. Display the prediction, actual outcome, and errors with clear labels and units.

Prediction: __________  Actual outcome: __________

Signed error: __________  Absolute error: __________

What does the absolute error mean in this situation?

Why must we keep the new outcome out of the historical list when evaluating this prediction?

A programmer's fixed rule predicts 30 minutes. Which method was closer for this one delivery? Does that prove it will always be better? Explain.

## Supported practice

Change only `actual_time` to 22.

Before running:

- Will the prediction change? Why?
- What signed error do you expect?
- What absolute error do you expect?

Run the code and explain whether the results match your predictions.

## Less-guided practice

Use historical delivery times `[35, 40, 45, 40]` and a separate actual delivery time of 43.

Calculate by hand before running:

- Total: __________
- Count: __________
- Prediction: __________
- Signed error: __________
- Absolute error: __________

Run the changed program. Explain why its predicted value differs from the original program's prediction.

## Independent practice

A different shop has fictional historical daily sales of `[8, 12, 10, 10]` items. The next day's actual sales are 13 items.

Build a program that:

1. Stores the historical sales separately from the actual outcome.
2. Estimates the next day's sales from the historical mean.
3. Displays the estimate and absolute error with labels.

Choose readable variable names yourself. Explain one factor your program ignores. Try to build without copying the complete delivery program.

Submit your runnable code, its output, and an explanation. Add a fifth historical sales value of 20, rerun, and explain the changed prediction while keeping actual sales separate.

## Debug and explain

Your teacher will assign one example. State the cause, correction, and expected result.

```python
print(predicted_Time)
```

```python
training_times = ["20", "25", "30", "25"]
total_time = sum(training_times)
```

```python
training_times = [20, 25, 30, 25, 40]
predicted_time = sum(training_times) / 4
```

Does every incorrect program produce an error message?

## Exit check: answer individually

1. Explain one difference between a human-written prediction rule and a model parameter learned from examples.
2. Predict the result of `sum([10, 20, 30]) / len([10, 20, 30])`.
3. Explain why `/ len(training_times)` handles a changing number of observations better than `/ 4`.
4. If the predicted time is 20 minutes and actual time is 17 minutes, what is the absolute error? What does it mean?
5. Give one reason our constant predictor could make poor predictions.

## Homework: 30 minutes

Create a fictional list of five numeric observations from a familiar situation. Use the mean to predict a separate new observation and calculate absolute error. Explain the data, calculation, discrepancy, and one limitation in four sentences. Add a sixth historical observation and explain how the count changes.

The goal is to explain and modify your program, not just reproduce it.
