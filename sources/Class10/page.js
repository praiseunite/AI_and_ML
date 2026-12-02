byId("load-example").addEventListener("click", () => {
    undoCode = byId("code-editor").value;
    byId("code-editor").value = examples["qubit_demo.py"];
    byId("undo-example").disabled = false;
    byId("example-status").textContent = "Loaded the qubit simulator. Undo restores your previous editor text.";
    save();
});

byId("undo-example").addEventListener("click", () => {
    if (undoCode === null) return;
    byId("code-editor").value = undoCode;
    undoCode = null;
    byId("undo-example").disabled = true;
    byId("example-status").textContent = "Restored your previous editor text.";
    save();
});

const numericPattern = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
const readNumber = id => {
    const el = byId(id);
    if ("valueAsNumber" in el) return el.valueAsNumber;
    const raw = String(el.value ?? "").trim();
    return numericPattern.test(raw) ? Number(raw) : NaN;
};
const formatNumber = value => String(Number(value.toFixed(6)));
const benches = [
    {fields: ["circuit", "shots"], result: "circuit-result", error: "circuit-error"},
    {fields: ["feature-angle"], result: "feature-result", error: "feature-error"},
];
for (const bench of benches) {
    for (const id of bench.fields) {
        const clear = () => {
            byId(bench.result).hidden = true;
            byId(bench.error).textContent = "";
            save();
        };
        byId(id).addEventListener("input", clear);
        byId(id).addEventListener("change", clear);
    }
}

byId("measure").addEventListener("click", () => {
    const shots = readNumber("shots");
    const result = byId("circuit-result");
    const error = byId("circuit-error");
    result.hidden = true;
    error.textContent = "";
    if (!Number.isInteger(shots) || shots < 1 || shots > 1000) {
        error.textContent = "Enter a whole number of shots from 1 to 1,000.";
        return;
    }

    let a = 1;
    let b = 0;
    for (const gate of byId("circuit").value.split(" ").filter(Boolean)) {
        if (gate === "H") {
            [a, b] = [(a + b) / Math.SQRT2, (a - b) / Math.SQRT2];
        } else if (gate === "Z") {
            b = -b;
        }
    }
    const pOne = b ** 2;
    let ones = 0;
    for (let shot = 0; shot < shots; shot++) {
        ones += Number(Math.random() < pOne);
    }
    byId("amplitude-output").textContent = "Amplitudes: (" + formatNumber(a) + ", " + formatNumber(b) + ")";
    byId("exact-output").textContent = "Exact probabilities: P(0) = " + formatNumber(a ** 2) + ", P(1) = " + formatNumber(pOne);
    byId("shot-output").textContent = shots + " shots: " + (shots - ones) + " zeros, " + ones + " ones";
    result.hidden = false;
});

byId("classify").addEventListener("click", () => {
    const angle = readNumber("feature-angle");
    const result = byId("feature-result");
    const error = byId("feature-error");
    result.hidden = true;
    error.textContent = "";
    if (!Number.isFinite(angle) || angle < 0 || angle > 180) {
        error.textContent = "Enter an angle between 0 and 180 degrees.";
        return;
    }

    const feature = Math.sin(angle * Math.PI / 360) ** 2;
    const low = feature;
    const high = 1 - feature;
    const label = Math.abs(low - high) <= 1e-12 ? "Tie" : low < high ? "Low" : "High";
    byId("feature-output").textContent = "Feature P(1) = " + formatNumber(feature);
    byId("distance-output").textContent = "Prototype distances: Low = " + formatNumber(low) + ", High = " + formatNumber(high);
    byId("label-output").textContent = "Predicted label: " + label;
    result.hidden = false;
});

/* PYTHON_RUNNER */
