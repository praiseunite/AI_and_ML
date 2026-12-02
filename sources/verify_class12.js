"use strict";
const fs = require("fs");
const path = require("path");
const assert = require("assert/strict");
const {setup} = require("./dom_mock");

const fixture = JSON.parse(fs.readFileSync(path.join(__dirname, ".verification/class12-fixture.json"), "utf8"));
const defaults = {
    "w-short": "2",
    "w-practical": "1",
    "w-python": "3",
    "b-prior": "0.1",
    "b-miss-cost": "10",
    "f-duration": "10",
    "f-packets": "150",
    "f-bytes": "30000",
    "f-threshold": "0.75",
    "example-choice": "final_practical.py",
};
const env = setup(fixture, defaults);
const {ids} = env;

// Case 1 default and weight change.
ids["run-case1"].click();
assert.equal(ids["case1-result"].hidden, false);
assert.equal(ids["case1-output"].textContent, "Ranked uncompleted: Quick Tips (5) · Python Lab (4) · Intro Script (3) (Already Done excluded)");

ids["w-practical"].value = "3";
ids["w-practical"].emit("input");
assert.equal(ids["case1-result"].hidden, true);
ids["run-case1"].click();
assert.equal(ids["case1-output"].textContent, "Ranked uncompleted: Python Lab (6) · Intro Script (5) · Quick Tips (5) (Already Done excluded)");

// Case 2 default and miss_cost = 2.
ids["run-case2"].click();
assert.equal(ids["case2-result"].hidden, false);
assert.equal(ids["case2-output"].textContent, "Posterior P(Fault|Alert) = 0.470588 | Loss(Inspect) = 1.058824, Loss(Ignore) = 4.705882 → Inspect");

ids["b-miss-cost"].value = "2";
ids["b-miss-cost"].emit("input");
assert.equal(ids["case2-result"].hidden, true);
assert.equal(ids["case1-result"].hidden, false);
ids["run-case2"].click();
assert.equal(ids["case2-output"].textContent, "Posterior P(Fault|Alert) = 0.470588 | Loss(Inspect) = 1.058824, Loss(Ignore) = 0.941176 → Ignore");

// Case 3 default, threshold = 0.60, and burst flow.
ids["run-case3"].click();
assert.equal(ids["case3-result"].hidden, false);
assert.equal(ids["case3-output"].textContent, "Raw: [15, 200] | Scaled: [0.5, 0.5] | Nearest: N1 (0.707107) → No flag");

ids["f-threshold"].value = "0.60";
ids["f-threshold"].emit("input");
assert.equal(ids["case3-result"].hidden, true);
assert.equal(ids["case2-result"].hidden, false);
ids["run-case3"].click();
assert.equal(ids["case3-output"].textContent, "Raw: [15, 200] | Scaled: [0.5, 0.5] | Nearest: N1 (0.707107) → Flag for review");

ids["f-threshold"].value = "0.75";
ids["f-packets"].value = "220";
ids["f-bytes"].value = "44000";
ids["run-case3"].click();
assert.equal(ids["case3-output"].textContent, "Raw: [22, 200] | Scaled: [1.2, 0.5] | Nearest: N2 (0.538516) → No flag");

// Validation checks.
for (const [field, bad, good, btn, res, err] of [
    ["w-short", ["", "abc", "NaN"], "2", "run-case1", "case1-result", "case1-error"],
    ["b-prior", ["-0.1", "1.1", "abc", ""], "0.1", "run-case2", "case2-result", "case2-error"],
    ["b-miss-cost", ["-1", "abc", ""], "10", "run-case2", "case2-result", "case2-error"],
    ["f-duration", ["0", "-2", "abc", ""], "10", "run-case3", "case3-result", "case3-error"],
    ["f-packets", ["0", "1.5", "abc", ""], "150", "run-case3", "case3-result", "case3-error"],
    ["f-bytes", ["-1", "1.5", "abc", ""], "30000", "run-case3", "case3-result", "case3-error"],
    ["f-threshold", ["-0.1", "abc", ""], "0.75", "run-case3", "case3-result", "case3-error"],
]) {
    for (const val of bad) {
        ids[field].value = val;
        ids[btn].click();
        assert.equal(ids[res].hidden, true);
        assert.ok(ids[err].textContent.length > 0);
    }
    ids[field].value = good;
}

// Load example and Undo.
ids["code-editor"].value = "print('custom edit')";
ids["load-example"].click();
assert.ok(ids["code-editor"].value.includes("def bayesian_decision"));
assert.equal(ids["undo-example"].disabled, false);
ids["undo-example"].click();
assert.equal(ids["code-editor"].value, "print('custom edit')");
assert.equal(ids["undo-example"].disabled, true);
ids["load-example"].click();

// Answers, progress, storage persistence, export, code download, print.
ids["review-answer"].value = "Dropping the 4-record site shifts the weighted mean even with fixed learning rate.";
ids["review-answer"].emit("input");
const comp = env.elements.find(e => e.dataset.complete === "review");
comp.checked = true;
comp.emit("change");
assert.equal(ids.progress.value, 1);

const restored = setup(fixture, defaults, Object.fromEntries(env.storage));
assert.equal(restored.ids["review-answer"].value, ids["review-answer"].value);
assert.equal(restored.ids.progress.value, 1);

const blocked = setup(fixture, defaults, {}, true);
assert.ok(blocked.ids["save-status"].textContent.includes("unavailable"));

ids["download-code"].click();
env.elements.find(e => "data-export" in e.attrs).click();
env.elements.find(e => "data-print" in e.attrs).click();
assert.equal(env.prints, 1);

(async () => {
    const pyText = await env.downloads.find(d => d.name === "my_class_12.py").blob.text();
    assert.ok(pyText.includes("def check_flow_novelty"));
    const ansText = await env.downloads.find(d => d.name === "class-12-my-answers.txt").blob.text();
    assert.ok(ansText.includes("CLASS 12"));
    assert.ok(ansText.includes("Dropping the 4-record site"));
    assert.ok(ansText.includes("PRACTICAL BENCH SETTINGS"));
    console.log("PASS: Class 12 DOM benches (Cases 1-3), validation, loader/Undo, persistence, and exports.");
})().catch(err => {
    console.error(err);
    process.exitCode = 1;
});
