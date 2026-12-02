"use strict";
const fs = require("fs");
const path = require("path");
const assert = require("assert/strict");
const {setup} = require("./dom_mock");

const fixture = JSON.parse(fs.readFileSync(path.join(__dirname, ".verification/class10-fixture.json"), "utf8"));
const defaults = {"circuit": "H H", "shots": "40", "feature-angle": "60", "example-choice": "qubit_demo.py"};
const env = setup(fixture, defaults);
const {ids} = env;

// Default H -> H gives P(0)=1, P(1)=0, 40 zeros, 0 ones.
ids["measure"].click();
assert.equal(ids["circuit-result"].hidden, false);
assert.equal(ids["amplitude-output"].textContent, "Amplitudes: (1, 0)");
assert.equal(ids["exact-output"].textContent, "Exact probabilities: P(0) = 1, P(1) = 0");
assert.equal(ids["shot-output"].textContent, "40 shots: 40 zeros, 0 ones");

// Changing circuit clears only circuit-result.
ids["classify"].click();
assert.equal(ids["feature-result"].hidden, false);
assert.equal(ids["feature-output"].textContent, "Feature P(1) = 0.25");
assert.equal(ids["distance-output"].textContent, "Prototype distances: Low = 0.25, High = 0.75");
assert.equal(ids["label-output"].textContent, "Predicted label: Low");

ids["circuit"].value = "H Z H";
ids["circuit"].emit("change");
assert.equal(ids["circuit-result"].hidden, true);
assert.equal(ids["feature-result"].hidden, false);

ids["measure"].click();
assert.equal(ids["circuit-result"].hidden, false);
assert.equal(ids["amplitude-output"].textContent, "Amplitudes: (0, 1)");
assert.equal(ids["exact-output"].textContent, "Exact probabilities: P(0) = 0, P(1) = 1");
assert.equal(ids["shot-output"].textContent, "40 shots: 0 zeros, 40 ones");

// H and H -> Z exact probabilities.
for (const [circuit, amp, exact] of [
    ["H", "Amplitudes: (0.707107, 0.707107)", "Exact probabilities: P(0) = 0.5, P(1) = 0.5"],
    ["H Z", "Amplitudes: (0.707107, -0.707107)", "Exact probabilities: P(0) = 0.5, P(1) = 0.5"],
    ["", "Amplitudes: (1, 0)", "Exact probabilities: P(0) = 1, P(1) = 0"],
]) {
    ids["circuit"].value = circuit;
    ids["measure"].click();
    assert.equal(ids["amplitude-output"].textContent, amp);
    assert.equal(ids["exact-output"].textContent, exact);
}

// Angle classifier at 90 and 120 degrees.
ids["feature-angle"].value = "90";
ids["feature-angle"].emit("input");
assert.equal(ids["feature-result"].hidden, true);
assert.equal(ids["circuit-result"].hidden, false);
ids["classify"].click();
assert.equal(ids["feature-output"].textContent, "Feature P(1) = 0.5");
assert.equal(ids["distance-output"].textContent, "Prototype distances: Low = 0.5, High = 0.5");
assert.equal(ids["label-output"].textContent, "Predicted label: Tie");

ids["feature-angle"].value = "120";
ids["classify"].click();
assert.equal(ids["feature-output"].textContent, "Feature P(1) = 0.75");
assert.equal(ids["distance-output"].textContent, "Prototype distances: Low = 0.75, High = 0.25");
assert.equal(ids["label-output"].textContent, "Predicted label: High");

// Validation checks.
for (const badShot of ["0", "-5", "1001", "12.5", "abc", ""]) {
    ids["shots"].value = badShot;
    ids["measure"].click();
    assert.equal(ids["circuit-result"].hidden, true);
    assert.ok(ids["circuit-error"].textContent.length > 0);
}
ids["shots"].value = "40";

for (const badAngle of ["-1", "181", "NaN", "abc", ""]) {
    ids["feature-angle"].value = badAngle;
    ids["classify"].click();
    assert.equal(ids["feature-result"].hidden, true);
    assert.ok(ids["feature-error"].textContent.length > 0);
}
ids["feature-angle"].value = "60";

// Load example and Undo.
ids["code-editor"].value = "print('custom edit')";
ids["load-example"].click();
assert.ok(ids["code-editor"].value.includes("def apply_gate"));
assert.equal(ids["undo-example"].disabled, false);
ids["undo-example"].click();
assert.equal(ids["code-editor"].value, "print('custom edit')");
assert.equal(ids["undo-example"].disabled, true);
ids["load-example"].click();

// Answers, progress, storage persistence, export, code download, print.
ids["practice-answer"].value = "After H->Z->H state is (0, 1), P(1)=1.";
ids["practice-answer"].emit("input");
const comp = env.elements.find(e => e.dataset.complete === "practice");
comp.checked = true;
comp.emit("change");
assert.equal(ids.progress.value, 1);

const restored = setup(fixture, defaults, Object.fromEntries(env.storage));
assert.equal(restored.ids["practice-answer"].value, ids["practice-answer"].value);
assert.equal(restored.ids["shots"].value, "40");
assert.equal(restored.ids["feature-angle"].value, "60");
assert.equal(restored.ids.progress.value, 1);

const blocked = setup(fixture, defaults, {}, true);
assert.ok(blocked.ids["save-status"].textContent.includes("unavailable"));

ids["download-code"].click();
env.elements.find(e => "data-export" in e.attrs).click();
env.elements.find(e => "data-print" in e.attrs).click();
assert.equal(env.prints, 1);

(async () => {
    const pyText = await env.downloads.find(d => d.name === "my_class_10.py").blob.text();
    assert.ok(pyText.includes("def classify_angle"));
    const ansText = await env.downloads.find(d => d.name === "class-10-my-answers.txt").blob.text();
    assert.ok(ansText.includes("CLASS 10"));
    assert.ok(ansText.includes("After H->Z->H state is (0, 1), P(1)=1."));
    assert.ok(ansText.includes("CIRCUIT AND FEATURE SETTINGS"));
    console.log("PASS: Class 10 DOM simulator, classifier (60/90/120), validation, loader/Undo, persistence, and exports.");
})().catch(err => {
    console.error(err);
    process.exitCode = 1;
});
