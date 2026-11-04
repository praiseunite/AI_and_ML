"use strict";
const byId=id=>document.getElementById(id);
const storageKey="aptech-ai-ml-tl07-v1";
const answerFields=Array.from(document.querySelectorAll("[data-answer]"));
const completions=Array.from(document.querySelectorAll("[data-complete]"));
const persisted=Array.from(document.querySelectorAll("[data-persist]"));
const examples=JSON.parse(byId("python-examples").textContent);
let canSave=true,undoCode=null;
function updateProgress(){const count=completions.filter(field=>field.checked).length;byId("progress").max=completions.length;byId("progress").value=count;byId("progress-label").textContent=count+" of "+completions.length+" activities marked complete";}
function state(){return {answers:Object.fromEntries(answerFields.map(field=>[field.dataset.answer,field.value])),completed:Object.fromEntries(completions.map(field=>[field.dataset.complete,field.checked])),inputs:Object.fromEntries(persisted.map(field=>[field.id,field.value])),code:byId("code-editor").value};}
function save(){updateProgress();if(!canSave)return;try{localStorage.setItem(storageKey,JSON.stringify(state()));byId("save-status").textContent="Saved in this browser. Export to keep a portable copy.";}catch(error){canSave=false;byId("save-status").textContent="Browser saving unavailable. Export before closing.";}}
try{const probe=storageKey+"-probe";localStorage.setItem(probe,"1");localStorage.removeItem(probe);const previous=JSON.parse(localStorage.getItem(storageKey)||"null");if(previous){answerFields.forEach(field=>{if(typeof previous.answers?.[field.dataset.answer]==="string")field.value=previous.answers[field.dataset.answer];});completions.forEach(field=>{field.checked=previous.completed?.[field.dataset.complete]===true;});persisted.forEach(field=>{if(typeof previous.inputs?.[field.id]==="string")field.value=previous.inputs[field.id];});if(typeof previous.code==="string")byId("code-editor").value=previous.code;}byId("save-status").textContent="Answers save in this browser. Export before changing devices.";}catch(error){canSave=false;byId("save-status").textContent="Browser saving unavailable. Export before closing.";}
[...answerFields,byId("code-editor")].forEach(field=>field.addEventListener("input",save));completions.forEach(field=>field.addEventListener("change",save));updateProgress();
function download(filename,content,type){const url=URL.createObjectURL(new Blob([content],{type}));const link=document.createElement("a");link.href=url;link.download=filename;document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
document.querySelectorAll("[data-export]").forEach(button=>button.addEventListener("click",()=>{const lines=["SESSION 7 — MY ANSWERS","Exported: "+new Date().toLocaleString(),""];answerFields.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push(label?label.textContent.trim():field.dataset.answer,field.value.trim()||"[Not answered]","");});lines.push("PYTHON EDITOR",byId("code-editor").value,"","MODEL, EVIDENCE, AND CLASSROOM COST INPUTS");persisted.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push((label?label.textContent.trim():field.id)+": "+(field.value||"[Blank]"));});lines.push("","Evidence: true = present/positive, false = absent/negative, unknown = unobserved (None).","All model probabilities and costs are fictional teaching assumptions.","Record observed outputs and support needed in your answers. No work is submitted automatically.");download("session-07-my-answers.txt",lines.join("\n"),"text/plain;charset=utf-8");byId("export-status").textContent="Your answer download was requested. Keep it with your final Python file.";}));
document.querySelectorAll("[data-print]").forEach(button=>button.addEventListener("click",()=>window.print()));
byId("download-code").addEventListener("click",()=>download("my_session_07.py",byId("code-editor").value+"\n","text/x-python;charset=utf-8"));
byId("load-example").addEventListener("click",()=>{const name=byId("example-choice").value;if(!Object.prototype.hasOwnProperty.call(examples,name)){byId("example-status").textContent="Choose one of the three supplied examples.";return;}undoCode=byId("code-editor").value;byId("code-editor").value=examples[name];byId("undo-example").disabled=false;byId("example-status").textContent="Loaded "+name+". "+(name==="decision_support.py"?"This compares classroom losses using supplied costs. ":name==="diagnosis_enumeration.py"?"This enumerates eight worlds; match model and evidence with the core file. ":"This computes exact inference; no parameters are learned. ")+"Predict before running; Undo retains your previous text.";save();});
byId("undo-example").addEventListener("click",()=>{if(undoCode===null)return;byId("code-editor").value=undoCode;undoCode=null;byId("undo-example").disabled=true;byId("example-status").textContent="Restored editor text from before the latest example load. Download to keep a copy.";save();});

function readProbability(id){const raw=byId(id).value.trim(),value=Number(raw);if(raw===""||!Number.isFinite(value)||value<0||value>1)throw Error("Enter decimal probabilities from 0 to 1 in every probability box. Use 0.05 for 5%; do not leave a probability blank.");return value;}
function readCost(id){const raw=byId(id).value.trim(),value=Number(raw);if(raw===""||!Number.isFinite(value)||value<=0)throw Error("Both classroom costs must be finite positive numbers in the same unit. Do not leave a cost blank.");return value;}
function readEvidence(id){const value=byId(id).value;if(value==="unknown")return null;if(value==="true")return true;if(value==="false")return false;throw Error("Choose Present/Positive, Absent/Negative, or Unobserved for each evidence variable.");}
function likelihood(observation,probabilityTrue){if(observation===null)return 1;return observation?probabilityTrue:1-probabilityTrue;}
function calculateModel(model,symptom,test){
    const rows=[];let conditionWeight=0,evidenceMass=0;
    for(const condition of [true,false]){
        const prior=condition?model.prior:1-model.prior;
        const symptomLikelihood=likelihood(symptom,model.symptom[condition]);
        const testLikelihood=likelihood(test,model.test[condition]);
        const weight=prior*symptomLikelihood*testLikelihood;
        evidenceMass+=weight;if(condition)conditionWeight=weight;
        rows.push({condition,prior,symptomLikelihood,testLikelihood,weight});
    }
    return {rows,conditionWeight,evidenceMass,posterior:evidenceMass===0?null:conditionWeight/evidenceMass};
}
function calculatePolicy(posterior,missCost,reviewCost){
    if(posterior===null)return {reviewLoss:null,routineLoss:null,threshold:null,policy:"No modeled choice: evidence impossible"};
    const reviewLoss=(1-posterior)*reviewCost,routineLoss=posterior*missCost;
    const scale=Math.max(missCost,reviewCost),threshold=(reviewCost/scale)/(missCost/scale+reviewCost/scale);
    const policy=reviewLoss<routineLoss?"Request review":routineLoss<reviewLoss?"Routine path":"Equal modeled loss: human review";
    return {reviewLoss,routineLoss,threshold,policy};
}
function formatNumber(value){if(value===null)return "Undefined";if(value>0&&value<0.000001)return value.toExponential(3);if(value>=1e12)return value.toExponential(3);return String(Number(value.toFixed(6)));}
function clearCalculation(){byId("calculation-result").hidden=true;byId("weight-rows").textContent="";byId("explorer-error").textContent="";byId("calculation-status").textContent="Inputs changed. Predict both weights and losses, then calculate.";}
persisted.forEach(field=>{const handler=()=>{if(field.id!=="example-choice")clearCalculation();save();};field.addEventListener("input",handler);field.addEventListener("change",handler);});
function addRow(values){const row=document.createElement("tr");values.forEach(value=>{const cell=document.createElement("td");cell.textContent=String(value);row.appendChild(cell);});byId("weight-rows").appendChild(row);}
byId("calculate").addEventListener("click",()=>{clearCalculation();try{
    const model={prior:readProbability("p-condition"),symptom:{true:readProbability("symptom-c"),false:readProbability("symptom-not-c")},test:{true:readProbability("test-c"),false:readProbability("test-not-c")}};
    const result=calculateModel(model,readEvidence("symptom-evidence"),readEvidence("test-evidence"));
    const policy=calculatePolicy(result.posterior,readCost("miss-cost"),readCost("review-cost"));
    byId("prior-result").textContent=formatNumber(model.prior);byId("posterior-result").textContent=formatNumber(result.posterior);byId("evidence-result").textContent=formatNumber(result.evidenceMass);
    result.rows.forEach(row=>addRow([row.condition?"True":"False",formatNumber(row.prior),formatNumber(row.symptomLikelihood),formatNumber(row.testLikelihood),formatNumber(row.weight)]));
    byId("mass-note").textContent="Condition-and-evidence weight: "+formatNumber(result.conditionWeight)+". Total evidence weight: "+formatNumber(result.evidenceMass)+". Posterior divides these two quantities.";
    byId("review-loss").textContent=formatNumber(policy.reviewLoss);byId("routine-loss").textContent=formatNumber(policy.routineLoss);byId("threshold-result").textContent=formatNumber(policy.threshold);
    byId("policy-result").textContent="Classroom policy: "+policy.policy+". Supplied costs express the consequences assumed in this simulation.";
    byId("inference-note").textContent=result.posterior===null?"The selected evidence has zero probability under this model. Its posterior and loss-based choice are undefined; check the model and observation.":"Exact inference follows the supplied conditionally independent graph and tables. Changing only costs affects losses and policy, not the posterior. This is not a clinical recommendation.";
    byId("calculation-result").hidden=false;byId("calculation-status").textContent="Calculated two hypothesis weights. "+(result.posterior===null?"Conditioning is undefined.":"Compare them with your hand calculation and matching Python settings.");save();
}catch(error){byId("explorer-error").textContent=error.message;byId("calculation-status").textContent="No result calculated. Correct the inputs and retry.";}});

/* PYTHON_RUNNER */
