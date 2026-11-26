"""Simulate one round of federated averaging for a one-number predictor."""

sites = {
    "A": [18, 22],
    "B": [24, 26, 28, 30],
    "C": [16],
}
starting_model = 20
learning_rate = 0.5
participants = ["A", "B", "C"]


def train_locally(values, model, rate):
    """Take one gradient step on mean half-squared error."""
    count = len(values)
    if count == 0:
        raise ValueError("A participating site needs at least one example.")
    local_mean = sum(values) / count
    delta = rate * (local_mean - model)
    return count, delta


def aggregate(updates, model):
    """Return the model after a record-count-weighted average of deltas."""
    total_count = sum(count for count, _ in updates)
    if total_count == 0:
        return model
    weighted_total = sum(count * delta for count, delta in updates)
    return model + weighted_total / total_count


def run_round(data, active_sites, model, rate):
    updates = []
    for name in active_sites:
        count, delta = train_locally(data[name], model, rate)
        print(f"{name} | count={count} | delta={delta:+g} | weighted delta={count * delta:+g}")
        updates.append((count, delta))
    if not updates:
        print("No updates received. Keeping the starting model.")
    total_count = sum(count for count, _ in updates)
    print(f"Total participating records: {total_count}")
    return aggregate(updates, model)


if __name__ == "__main__":
    next_model = run_round(sites, participants, starting_model, learning_rate)
    print(f"Next model: {next_model:.6f}")
