"""One-step gradient adaptation of a constant predictor on a few-shot task."""

starting_param = 20.0
learning_rate = 0.5
support_set = [26, 30]
query_set = [25, 29]


def adapt_one_step(start, support, rate):
    """Take one gradient step on mean half-squared error using the support set."""
    if not support:
        raise ValueError("Support set must contain at least one example.")
    support_mean = sum(support) / len(support)
    adapted = start + rate * (support_mean - start)
    return support_mean, adapted


def mean_absolute_error(prediction, targets):
    """Evaluate a prediction on a separate list of target values."""
    if not targets:
        raise ValueError("Query set must contain at least one example.")
    errors = [abs(target - prediction) for target in targets]
    return sum(errors) / len(errors)


if __name__ == "__main__":
    support_mean, adapted_param = adapt_one_step(
        starting_param, support_set, learning_rate
    )
    mae_before = mean_absolute_error(starting_param, query_set)
    mae_after = mean_absolute_error(adapted_param, query_set)

    print(f"Algorithm: one-step inner-loop gradient adaptation (no outer MAML loop)")
    print(f"Start: {starting_param:.6f} | Learning rate: {learning_rate:.6f}")
    print(f"Support set ({len(support_set)} examples): {support_set} | Mean: {support_mean:.6f}")
    print(f"Adapted parameter: {adapted_param:.6f}")
    print(f"Query set ({len(query_set)} examples): {query_set}")
    print(f"Query MAE before adaptation: {mae_before:.6f}")
    print(f"Query MAE after adaptation:  {mae_after:.6f}")
