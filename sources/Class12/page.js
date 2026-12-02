byId("load-example").addEventListener("click", () => {
    undoCode = byId("code-editor").value;
    byId("code-editor").value = examples["final_practical.py"];
    byId("undo-example").disabled = false;
    byId("example-status").textContent = "Loaded the final practical script. Undo restores your previous editor text.";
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
    {fields: ["w-short", "w-practical", "w-python"], result: "case1-result", error: "case1-error"},
    {fields: ["b-prior", "b-miss-cost"], result: "case2-result", error: "case2-error"},
    {fields: ["f-duration", "f-packets", "f-bytes", "f-threshold"], result: "case3-result", error: "case3-error"},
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

const catalog = [
    {name: "Intro Script", features: [1, 1, 0], completed: false},
    {name: "Python Lab", features: [0, 1, 1], completed: false},
    {name: "Quick Tips", features: [1, 0, 1], completed: false},
    {name: "Already Done", features: [1, 1, 1], completed: true},
];

byId("run-case1").addEventListener("click", () => {
    const result = byId("case1-result");
    const error = byId("case1-error");
    result.hidden = true;
    error.textContent = "";
    const weights = ["w-short", "w-practical", "w-python"].map(readNumber);
    if (weights.some(w => !Number.isFinite(w))) {
        error.textContent = "Enter finite numeric weights for all three features.";
        return;
    }
    const ranked = catalog
        .filter(item => !item.completed)
        .map(item => ({
            name: item.name,
            score: item.features.reduce((acc, x, idx) => acc + x * weights[idx], 0),
        }))
        .sort((a, b) => (b.score - a.score) || a.name.localeCompare(b.name));
    byId("case1-output").textContent = "Ranked uncompleted: " + ranked.map(r => r.name + " (" + formatNumber(r.score) + ")").join(" · ") + " (Already Done excluded)";
    result.hidden = false;
});

byId("run-case2").addEventListener("click", () => {
    const result = byId("case2-result");
    const error = byId("case2-error");
    result.hidden = true;
    error.textContent = "";
    const prior = readNumber("b-prior");
    const missCost = readNumber("b-miss-cost");
    if (!Number.isFinite(prior) || prior < 0 || prior > 1) {
        error.textContent = "Enter a prior probability between 0 and 1.";
        return;
    }
    if (!Number.isFinite(missCost) || missCost < 0) {
        error.textContent = "Enter a nonnegative miss-fault cost.";
        return;
    }
    const wFault = prior * 0.80;
    const wOk = (1 - prior) * 0.10;
    const evidence = wFault + wOk;
    const postFault = wFault / evidence;
    const postOk = wOk / evidence;
    const lossInspect = 2 * postOk;
    const lossIgnore = missCost * postFault;
    const action = lossInspect <= lossIgnore ? "Inspect" : "Ignore";
    byId("case2-output").textContent = "Posterior P(Fault|Alert) = " + formatNumber(postFault) + " | Loss(Inspect) = " + formatNumber(lossInspect) + ", Loss(Ignore) = " + formatNumber(lossIgnore) + " → " + action;
    result.hidden = false;
});

const refCorners = [
    ["N1", 0, 0],
    ["N2", 1, 0],
    ["N3", 0, 1],
    ["N4", 1, 1],
];

byId("run-case3").addEventListener("click", () => {
    const result = byId("case3-result");
    const error = byId("case3-error");
    result.hidden = true;
    error.textContent = "";
    const duration = readNumber("f-duration");
    const packets = readNumber("f-packets");
    const bytes = readNumber("f-bytes");
    const threshold = readNumber("f-threshold");
    if (!Number.isFinite(duration) || duration <= 0) {
        error.textContent = "Duration must be positive.";
        return;
    }
    if (!Number.isInteger(packets) || packets < 1) {
        error.textContent = "Packets must be a whole number ≥ 1.";
        return;
    }
    if (!Number.isInteger(bytes) || bytes < 0) {
        error.textContent = "Bytes must be a whole number ≥ 0.";
        return;
    }
    if (!Number.isFinite(threshold) || threshold < 0) {
        error.textContent = "Threshold must be ≥ 0.";
        return;
    }
    const rate = packets / duration;
    const size = bytes / packets;
    const sx = (rate - 10) / 10;
    const sy = (size - 100) / 200;
    let nearestName = refCorners[0][0];
    let nearestDist = Infinity;
    for (const [name, rx, ry] of refCorners) {
        const d = Math.hypot(sx - rx, sy - ry);
        if (d < nearestDist) {
            nearestDist = d;
            nearestName = name;
        }
    }
    const flagged = nearestDist > threshold;
    byId("case3-output").textContent = "Raw: [" + formatNumber(rate) + ", " + formatNumber(size) + "] | Scaled: [" + formatNumber(sx) + ", " + formatNumber(sy) + "] | Nearest: " + nearestName + " (" + formatNumber(nearestDist) + ") → " + (flagged ? "Flag for review" : "No flag");
    result.hidden = false;
});

/* PYTHON_RUNNER */
