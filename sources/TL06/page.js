"use strict";
const byId=id=>document.getElementById(id);
const storageKey="aptech-ai-ml-tl06-v1";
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
document.querySelectorAll("[data-export]").forEach(button=>button.addEventListener("click",()=>{const lines=["SESSION 6 — MY ANSWERS","Exported: "+new Date().toLocaleString(),""];answerFields.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push(label?label.textContent.trim():field.dataset.answer,field.value.trim()||"[Not answered]","");});lines.push("PYTHON EDITOR",byId("code-editor").value,"","MODEL AND EVIDENCE INPUTS");persisted.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push((label?label.textContent.trim():field.id)+": "+(field.value||"[Blank]"));});lines.push("","Evidence: true = Yes, false = No, unknown = unobserved (None).","Record observed outputs and any support needed in your answers. No work is submitted automatically.");download("session-06-my-answers.txt",lines.join("\n"),"text/plain;charset=utf-8");byId("export-status").textContent="Your answer download was requested. Keep it with your final Python file.";}));
document.querySelectorAll("[data-print]").forEach(button=>button.addEventListener("click",()=>window.print()));
byId("download-code").addEventListener("click",()=>download("my_session_06.py",byId("code-editor").value+"\n","text/x-python;charset=utf-8"));
byId("load-example").addEventListener("click",()=>{const name=byId("example-choice").value;if(!Object.prototype.hasOwnProperty.call(examples,name)){byId("example-status").textContent="Choose one of the three supplied examples.";return;}undoCode=byId("code-editor").value;byId("code-editor").value=examples[name];byId("undo-example").disabled=false;byId("example-status").textContent="Loaded "+name+". "+(name==="elimination_demo.py"?"Traffic is unobserved in this example. ":name==="rejection_sampling.py"?"This estimates the posterior by sampling. ":"")+"Predict the output before running; Undo retains your previous text.";save();});
byId("undo-example").addEventListener("click",()=>{if(undoCode===null)return;byId("code-editor").value=undoCode;undoCode=null;byId("undo-example").disabled=true;byId("example-status").textContent="Restored editor text from before the latest example load. Download to keep a copy.";save();});

function readProbability(id){const raw=byId(id).value.trim(),value=Number(raw);if(raw===""||!Number.isFinite(value)||value<0||value>1)throw Error("Enter decimal probabilities from 0 to 1 in every numeric box. Use 0.2 for 20%, and do not leave a probability blank.");return value;}
function readEvidence(id){const raw=byId(id).value;if(raw==="unknown")return null;if(raw==="true")return true;if(raw==="false")return false;throw Error("Choose Yes, No, or Unobserved for each evidence variable.");}
function stateProbability(state,probabilityTrue){return state?probabilityTrue:1-probabilityTrue;}
function calculateNetwork(model,lateEvidence,trafficEvidence){
    const rows=[];let evidenceMass=0,rainMass=0,totalMass=0;
    for(const rain of [true,false])for(const traffic of [true,false])for(const late of [true,false]){
        const probability=stateProbability(rain,model.pRain)*stateProbability(traffic,model.pTraffic)*stateProbability(late,model.lateTrue[rain][traffic]);
        const matches=(lateEvidence===null||late===lateEvidence)&&(trafficEvidence===null||traffic===trafficEvidence);
        totalMass+=probability;if(matches){evidenceMass+=probability;if(rain)rainMass+=probability;}
        rows.push({rain,traffic,late,probability,matches,inNumerator:matches&&rain});
    }
    return {rows,totalMass,evidenceMass,rainMass,posterior:evidenceMass===0?null:rainMass/evidenceMass};
}
function formatProbability(value){if(value===null)return "Undefined";if(value>0&&value<0.000001)return value.toExponential(3);return String(Math.round(value*1000000)/1000000);}
function clearInference(){byId("inference-result").hidden=true;byId("world-rows").textContent="";byId("explorer-error").textContent="";byId("inference-status").textContent="Inputs changed. Predict the compatible worlds, then calculate.";}
persisted.forEach(field=>{const handler=()=>{if(field.id!=="example-choice")clearInference();save();};field.addEventListener("input",handler);field.addEventListener("change",handler);});
function addRow(values){const row=document.createElement("tr");values.forEach(value=>{const cell=document.createElement("td");cell.textContent=String(value);row.appendChild(cell);});byId("world-rows").appendChild(row);}
byId("infer").addEventListener("click",()=>{clearInference();try{
    const model={pRain:readProbability("p-rain"),pTraffic:readProbability("p-traffic"),lateTrue:{true:{true:readProbability("late-tt"),false:readProbability("late-tf")},false:{true:readProbability("late-ft"),false:readProbability("late-ff")}}};
    const late=readEvidence("late-evidence"),traffic=readEvidence("traffic-evidence"),result=calculateNetwork(model,late,traffic);
    byId("prior-result").textContent=formatProbability(model.pRain);byId("posterior-result").textContent=formatProbability(result.posterior);byId("evidence-result").textContent=formatProbability(result.evidenceMass);
    result.rows.forEach(row=>addRow([row.rain?"Yes":"No",row.traffic?"Yes":"No",row.late?"Yes":"No",formatProbability(row.probability),row.matches?"Yes":"No",row.inNumerator?"Yes":"No"]));
    byId("mass-note").textContent="Rain-and-evidence mass: "+formatProbability(result.rainMass)+". Evidence mass: "+formatProbability(result.evidenceMass)+". All eight joint worlds sum to "+formatProbability(result.totalMass)+".";
    byId("inference-note").textContent=result.posterior===null?"The selected evidence has zero probability under this model. Its conditional probability is undefined; check whether the model can represent the observation.":"Posterior = Rain-and-evidence mass / evidence mass. This answer follows the supplied graph and tables; it does not validate their real-world assumptions.";
    byId("inference-result").hidden=false;byId("inference-status").textContent="Exact enumeration: "+result.rows.filter(row=>row.matches).length+" of 8 assignments match the selected observations. "+(result.posterior===null?"Conditioning is undefined.":"Compare the two totals with your hand calculation.");save();
}catch(error){byId("explorer-error").textContent=error.message;byId("inference-status").textContent="No inference calculated. Correct the inputs and retry.";}});

/* PYTHON_RUNNER */
