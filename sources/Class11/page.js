byId("load-example").addEventListener("click", () => {
    undoCode = byId("code-editor").value;
    byId("code-editor").value = examples["few_shot_adapt.py"];
    byId("undo-example").disabled = false;
    byId("example-status").textContent = "Loaded the few-shot adaptation script. Undo restores your previous editor text.";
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
const parseNumberList = (id, label) => {
    const tokens = String(byId(id).value ?? "").split(",").map(s => s.trim()).filter(Boolean);
    if (tokens.length === 0) throw Error("Enter at least one number for the " + label + ".");
    return tokens.map(token => {
        const value = Number(token);
        if (!numericPattern.test(token) || !Number.isFinite(value)) {
            throw Error("Enter valid comma-separated numbers for the " + label + ".");
        }
        return value;
    });
};
const formatNumber = value => String(Number(value.toFixed(6)));

for (const id of ["start-param", "adapt-rate", "support-values", "query-values"]) {
    const clear = () => {
        byId("adapt-result").hidden = true;
        byId("adapt-error").textContent = "";
        byId("adapt-status").textContent = "Inputs changed. Predict the adapted parameter and query MAEs before calculating.";
        save();
    };
    byId(id).addEventListener("input", clear);
    byId(id).addEventListener("change", clear);
}

byId("run-adapt").addEventListener("click", () => {
    const result = byId("adapt-result");
    const error = byId("adapt-error");
    const status = byId("adapt-status");
    result.hidden = true;
    error.textContent = "";
    try {
        const w0 = readNumber("start-param");
        if (!Number.isFinite(w0)) throw Error("Enter a finite starting parameter w0.");
        const rate = readNumber("adapt-rate");
        if (!Number.isFinite(rate) || rate < 0 || rate > 1) {
            throw Error("Enter a learning rate between 0 and 1.");
        }
        const support = parseNumberList("support-values", "support set");
        const query = parseNumberList("query-values", "query set");

        const supportMean = support.reduce((acc, v) => acc + v, 0) / support.length;
        const adapted = w0 + rate * (supportMean - w0);
        const maeBefore = query.reduce((acc, y) => acc + Math.abs(y - w0), 0) / query.length;
        const maeAfter = query.reduce((acc, y) => acc + Math.abs(y - adapted), 0) / query.length;

        byId("support-summary").textContent = "Support mean (" + support.length + " examples): " + formatNumber(supportMean);
        byId("adapted-output").textContent = "Adapted parameter: " + formatNumber(adapted);
        byId("mae-output").textContent = "Query MAE (" + query.length + " examples): before = " + formatNumber(maeBefore) + ", after = " + formatNumber(maeAfter);
        result.hidden = false;
        status.textContent = "Calculated one-step inner-loop adaptation (no outer MAML loop).";
    } catch (err) {
        status.textContent = "";
        error.textContent = err.message;
    }
});

/* PYTHON_RUNNER */
