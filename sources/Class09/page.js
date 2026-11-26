byId("load-example").addEventListener("click", () => {
    undoCode = byId("code-editor").value;
    byId("code-editor").value = examples["federated_average.py"];
    byId("undo-example").disabled = false;
    byId("example-status").textContent = "Loaded the round simulator. Undo restores your previous editor text.";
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

const sites = {A: [18, 22], B: [24, 26, 28, 30], C: [16]};
const startingModel = 20;
const formatNumber = value => String(Number(value.toFixed(6)));

persisted.filter(field => field.id !== "example-choice").forEach(field => {
    field.addEventListener("input", () => {
        byId("round-result").hidden = true;
        byId("round-error").textContent = "";
        byId("round-status").textContent = "Settings changed. Predict the new model before calculating.";
        save();
    });
});

byId("calculate-round").addEventListener("click", () => {
    const input = byId("learning-rate");
    const rate = input.valueAsNumber;
    const error = byId("round-error");
    const status = byId("round-status");
    const result = byId("round-result");
    error.textContent = "";
    if (!Number.isFinite(rate) || rate < 0 || rate > 1) {
        result.hidden = true;
        status.textContent = "";
        error.textContent = "Enter a learning rate between 0 and 1.";
        return;
    }

    const table = byId("site-results");
    table.replaceChildren();
    let totalCount = 0;
    let weightedTotal = 0;
    for (const [name, values] of Object.entries(sites)) {
        if (!byId("site-" + name.toLowerCase()).checked) continue;
        const count = values.length;
        const mean = values.reduce((total, value) => total + value, 0) / count;
        const delta = rate * (mean - startingModel);
        totalCount += count;
        weightedTotal += count * delta;
        const row = document.createElement("tr");
        for (const value of [name, count, mean, delta, count * delta]) {
            const cell = document.createElement("td");
            cell.textContent = typeof value === "number" ? formatNumber(value) : value;
            row.appendChild(cell);
        }
        table.appendChild(row);
    }
    const nextModel = totalCount === 0 ? startingModel : startingModel + weightedTotal / totalCount;
    byId("round-summary").textContent = totalCount === 0
        ? "No updates received. The model stays at " + startingModel + "."
        : startingModel + " + (" + formatNumber(weightedTotal) + " / " + totalCount + ") = " + formatNumber(nextModel);
    result.hidden = false;
    status.textContent = "Round calculated.";
});

/* PYTHON_RUNNER */
