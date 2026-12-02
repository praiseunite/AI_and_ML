"use strict";
const fs = require("fs");
const path = require("path");
const assert = require("assert/strict");
const {setup} = require("./dom_mock");

const fixture = JSON.parse(fs.readFileSync(path.join(__dirname, ".verification/class11-fixture.json"), "utf8"));
const defaults = {
    "start-param": "20",
    "adapt-rate": "0.5",
    "support-values": "26, 30",
    "query-values": "25, 29",
    "example-choice": "few_shot_adapt.py",
};
const env = setup(fixture, defaults);
const {ids} = env;

// Default worked example.
ids["run-adapt"].click();
assert.equal(ids["adapt-result"].hidden, false);
assert.equal(ids["support-summary"].textContent, "Support mean (2 examples): 28");
assert.equal(ids["adapted-output"].textContent, "Adapted parameter: 24");
assert.equal(ids["mae-output"].textContent, "Query MAE (2 examples): before = 7, after = 3");

// Guided practice: rate = 1.0, then w0 = 10 at rate = 0.5.
ids["adapt-rate"].value = "1";
ids["adapt-rate"].emit("input");
assert.equal(ids["adapt-result"].hidden, true);
ids["run-adapt"].click();
assert.equal(ids["adapted-output"].textContent, "Adapted parameter: 28");
assert.equal(ids["mae-output"].textContent, "Query MAE (2 examples): before = 7, after = 2");

ids["adapt-rate"].value = "0.5";
ids["start-param"].value = "10";
ids["run-adapt"].click();
assert.equal(ids["adapted-output"].textContent, "Adapted parameter: 19");
assert.equal(ids["mae-output"].textContent, "Query MAE (2 examples): before = 17, after = 8");

// Independent variation: support = [26, 18] at w0 = 20, rate = 0.5.
ids["start-param"].value = "20";
ids["support-values"].value = "26, 18";
ids["run-adapt"].click();
assert.equal(ids["support-summary"].textContent, "Support mean (2 examples): 22");
assert.equal(ids["adapted-output"].textContent, "Adapted parameter: 21");
assert.equal(ids["mae-output"].textContent, "Query MAE (2 examples): before = 7, after = 6");

// Task B (self-study): support = [10, 14], query = [11, 15].
ids["support-values"].value = "10, 14";
ids["query-values"].value = "11, 15";
ids["run-adapt"].click();
assert.equal(ids["support-summary"].textContent, "Support mean (2 examples): 12");
assert.equal(ids["adapted-output"].textContent, "Adapted parameter: 16");
assert.equal(ids["mae-output"].textContent, "Query MAE (2 examples): before = 7, after = 3");

// Validation checks.
for (const [field, bad, good] of [
    ["start-param", ["", "abc", "NaN"], "20"],
    ["adapt-rate", ["-0.1", "1.1", "abc", ""], "0.5"],
    ["support-values", ["", " , ", "26, abc"], "26, 30"],
    ["query-values", ["", " , ", "25, NaN"], "25, 29"],
]) {
    for (const val of bad) {
        ids[field].value = val;
        ids["run-adapt"].click();
        assert.equal(ids["adapt-result"].hidden, true);
        assert.ok(ids["adapt-error"].textContent.length > 0);
    }
    ids[field].value = good;
}

// Load example and Undo.
ids["code-editor"].value = "print('custom edit')";
ids["load-example"].click();
assert.ok(ids["code-editor"].value.includes("def adapt_one_step"));
assert.equal(ids["undo-example"].disabled, false);
ids["undo-example"].click();
assert.equal(ids["code-editor"].value, "print('custom edit')");
assert.equal(ids["undo-example"].disabled, true);
ids["load-example"].click();

// Answers, progress, storage persistence, export, code download, print.
ids["practice-answer"].value = "Changing 30 to 18 drops adapted parameter from 24 to 21 and raises query MAE to 6.";
ids["practice-answer"].emit("input");
const comp = env.elements.find(e => e.dataset.complete === "practice");
comp.checked = true;
comp.emit("change");
assert.equal(ids.progress.value, 1);

const restored = setup(fixture, defaults, Object.fromEntries(env.storage));
assert.equal(restored.ids["practice-answer"].value, ids["practice-answer"].value);
assert.equal(restored.ids["support-values"].value, "26, 30");
assert.equal(restored.ids.progress.value, 1);

const blocked = setup(fixture, defaults, {}, true);
assert.ok(blocked.ids["save-status"].textContent.includes("unavailable"));

ids["download-code"].click();
env.elements.find(e => "data-export" in e.attrs).click();
env.elements.find(e => "data-print" in e.attrs).click();
assert.equal(env.prints, 1);

(async () => {
    const pyText = await env.downloads.find(d => d.name === "my_class_11.py").blob.text();
    assert.ok(pyText.includes("def mean_absolute_error"));
    const ansText = await env.downloads.find(d => d.name === "class-11-my-answers.txt").blob.text();
    assert.ok(ansText.includes("CLASS 11"));
    assert.ok(ansText.includes("Changing 30 to 18"));
    assert.ok(ansText.includes("ADAPTATION SETTINGS"));
    console.log("PASS: Class 11 DOM bench, validation, loader/Undo, persistence, and exports.");
})().catch(err => {
    console.error(err);
    process.exitCode = 1;
});
