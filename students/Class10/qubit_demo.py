"""Simulate one qubit, sample measurements and classify an encoded angle."""
import math
import random


gates = ["H", "H"]
shots = 40
feature_angle = 60


def apply_gate(state, gate):
    a, b = state
    if gate == "H":
        return ((a + b) / math.sqrt(2), (a - b) / math.sqrt(2))
    if gate == "Z":
        return (a, -b)
    raise ValueError(f"Unknown gate: {gate}")


def circuit_state(sequence):
    state = (1.0, 0.0)
    for gate in sequence:
        state = apply_gate(state, gate)
    return state


def probabilities(state):
    return tuple(amplitude ** 2 for amplitude in state)


def count_ones(probability, count, seed=7):
    rng = random.Random(seed)
    return sum(rng.random() < probability for _ in range(count))


def encode_angle(degrees):
    half_angle = math.radians(degrees) / 2
    return (math.cos(half_angle), math.sin(half_angle))


def classify_angle(degrees, prototypes):
    feature = probabilities(encode_angle(degrees))[1]
    distances = {
        label: abs(feature - probabilities(encode_angle(angle))[1])
        for label, angle in prototypes.items()
    }
    low, high = distances["Low"], distances["High"]
    if math.isclose(low, high, rel_tol=0, abs_tol=1e-12):
        return feature, distances, "Tie"
    return feature, distances, "Low" if low < high else "High"


if __name__ == "__main__":
    state = circuit_state(gates)
    p_zero, p_one = probabilities(state)
    ones = count_ones(p_one, shots)
    print(f"Gates: {gates}")
    print(f"Amplitudes: ({state[0]:.6f}, {state[1]:.6f})")
    print(f"Exact: P(0)={p_zero:.6f}, P(1)={p_one:.6f}")
    print(f"{shots} shots: {shots - ones} zeros, {ones} ones")

    prototypes = {"Low": 0, "High": 180}
    feature, distances, label = classify_angle(feature_angle, prototypes)
    print(f"Angle {feature_angle} degrees: feature={feature:.6f}")
    print(f"Prototype distances: Low={distances['Low']:.6f}, High={distances['High']:.6f}")
    print(f"Predicted label: {label}")
