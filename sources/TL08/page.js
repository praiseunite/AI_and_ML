"use strict";
const byId=id=>document.getElementById(id);
const storageKey="aptech-ai-ml-tl08-v1";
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
document.querySelectorAll("[data-export]").forEach(button=>button.addEventListener("click",()=>{const lines=["SESSION 8 — MY ANSWERS","Exported: "+new Date().toLocaleString(),""];answerFields.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push(label?label.textContent.trim():field.dataset.answer,field.value.trim()||"[Not answered]","");});lines.push("PYTHON EDITOR",byId("code-editor").value,"","REFERENCE AND THRESHOLD INPUTS");persisted.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push((label?label.textContent.trim():field.id)+": "+(field.value||"[Blank]"));});lines.push("","Z-score uses population SD; IQR uses median of halves, excluding the odd middle item.","Strict comparisons: boundary equality is not flagged. Flags do not establish causes.","Record observed outputs and support needed in your answers. No work is submitted automatically.");download("session-08-my-answers.txt",lines.join("\n"),"text/plain;charset=utf-8");byId("export-status").textContent="Your answer download was requested. Keep it with your final Python file.";}));
document.querySelectorAll("[data-print]").forEach(button=>button.addEventListener("click",()=>window.print()));
byId("download-code").addEventListener("click",()=>download("my_session_08.py",byId("code-editor").value+"\n","text/x-python;charset=utf-8"));
byId("load-example").addEventListener("click",()=>{const name=byId("example-choice").value;if(!Object.prototype.hasOwnProperty.call(examples,name)){byId("example-status").textContent="Choose one of the three supplied examples.";return;}undoCode=byId("code-editor").value;byId("code-editor").value=examples[name];byId("undo-example").disabled=false;const guidance=name==="iqr_detector.py"?"This uses median-of-halves quartiles and a different default reference. ":name==="evaluation_report.py"?"This evaluates fixed labelled cases with a separate z-score reference. ":"This fits population SD on reference values and scores new queries. ";byId("example-status").textContent="Loaded "+name+". "+guidance+"Predict before running; Undo retains your previous text.";save();});
byId("undo-example").addEventListener("click",()=>{if(undoCode===null)return;byId("code-editor").value=undoCode;undoCode=null;byId("undo-example").disabled=true;byId("example-status").textContent="Restored editor text from before the latest example load. Download to keep a copy.";save();});

const numericPattern=/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
function parseFinite(raw){const token=raw.trim(),number=Number(token);if(!numericPattern.test(token)||!Number.isFinite(number))throw Error("Enter finite decimal numbers; blanks, text, Infinity and NaN are not valid values.");return number;}
function readNumber(id,nonnegative=false){const number=parseFinite(byId(id).value);if(nonnegative&&number<0)throw Error("Thresholds and fence multipliers must be zero or positive.");return number;}
function readReference(){const raw=byId("reference-values").value.trim();if(!raw||raw.split(",").some(part=>!part.trim()))throw Error("Enter reference numbers separated by commas or whitespace, without empty comma entries or Python brackets.");return raw.split(/[\s,]+/).map(parseFinite);}
function fitZ(values){
    const mean=values.reduce((total,value)=>total+value,0)/values.length;
    const squaredTotal=values.reduce((total,value)=>total+(value-mean)**2,0),variance=squaredTotal/values.length,sd=Math.sqrt(variance);
    if(!Number.isFinite(mean)||!Number.isFinite(sd)||(sd===0&&values.some(value=>value!==mean)))throw Error("This numeric scale overflows or loses the reference spread. Rescale all values in a common unit and retry.");
    return {mean,variance,sd};
}
function inspectZ(value,model,cutoff){if(model.sd===0)return {value,z:null,flag:null};const z=(value-model.mean)/model.sd;if(!Number.isFinite(z))throw Error("This numeric scale overflows the score. Rescale reference and query together and retry.");return {value,z,flag:Math.abs(z)>cutoff};}
function median(values){const ordered=[...values].sort((a,b)=>a-b),middle=Math.floor(ordered.length/2);return ordered.length%2===1?ordered[middle]:(ordered[middle-1]+ordered[middle])/2;}
function fitIQR(values,factor){const ordered=[...values].sort((a,b)=>a-b),middle=Math.floor(ordered.length/2),q1=median(ordered.slice(0,middle)),q3=median(ordered.slice(middle+(ordered.length%2))),iqr=q3-q1,lower=q1-factor*iqr,upper=q3+factor*iqr;if(![q1,q3,iqr,lower,upper].every(Number.isFinite))throw Error("This numeric scale overflows the fences. Rescale all values in a common unit and retry.");return {q1,q3,iqr,lower,upper};}
function inspectIQR(value,model){return {value,flag:model.iqr===0?null:value<model.lower||value>model.upper};}
function safeRatio(numerator,denominator){return denominator===0?null:numerator/denominator;}
const labelledCases=[{name:"A",value:18,actual:false},{name:"B",value:22,actual:false},{name:"C",value:24,actual:false},{name:"D",value:27,actual:true},{name:"E",value:12,actual:true},{name:"F",value:25,actual:false},{name:"G",value:23,actual:true},{name:"H",value:20,actual:false}];
function evaluateSet(reference,cases,threshold){
    const model=fitZ(reference),rows=[],counts={TP:0,FP:0,FN:0,TN:0};if(model.sd===0)return {model,rows,counts,metrics:null};
    for(const item of cases){const scored=inspectZ(item.value,model,threshold),outcome=scored.flag?(item.actual?"TP":"FP"):(item.actual?"FN":"TN");counts[outcome]++;rows.push({...item,...scored,outcome});}
    const {TP:tp,FP:fp,FN:fn,TN:tn}=counts;
    const metrics={precision:safeRatio(tp,tp+fp),recall:safeRatio(tp,tp+fn),specificity:safeRatio(tn,tn+fp),false_positive_rate:safeRatio(fp,fp+tn),accuracy:safeRatio(tp+tn,tp+fp+fn+tn),f1:safeRatio(2*tp,2*tp+fp+fn)};
    return {model,rows,counts,metrics};
}
function formatNumber(value){if(value===null)return "Undefined";const magnitude=Math.abs(value);if(magnitude>0&&(magnitude<1e-6||magnitude>=1e12))return value.toExponential(3);return String(Number(value.toFixed(6)));}
function clearDetector(){byId("detector-result").hidden=true;byId("detector-error").textContent="";byId("detector-status").textContent="Inputs changed. Predict the reference, score/fences and query flag, then calculate.";}
function clearEvaluation(){byId("evaluation-result").hidden=true;byId("case-rows").textContent="";byId("metric-rows").textContent="";byId("evaluation-error").textContent="";byId("evaluation-status").textContent="Threshold changed. Predict four counts, then evaluate.";}
persisted.forEach(field=>{const handler=()=>{if(field.id==="evaluation-threshold")clearEvaluation();else if(field.id!=="example-choice")clearDetector();save();};field.addEventListener("input",handler);field.addEventListener("change",handler);});
function addRow(target,values){const row=document.createElement("tr");for(const value of values){const cell=document.createElement("td");cell.textContent=String(value);row.appendChild(cell);}byId(target).appendChild(row);}
byId("inspect").addEventListener("click",()=>{clearDetector();try{
    const method=byId("detector-method").value;if(!["zscore","iqr"].includes(method))throw Error("Choose Z-score or IQR.");
    const reference=readReference(),value=readNumber("query-value");if(reference.length<(method==="zscore"?2:4))throw Error(method==="zscore"?"Z-score needs at least two reference values.":"Median-of-halves IQR needs at least four reference values.");
    let flag;
    if(method==="zscore"){
        const threshold=readNumber("z-threshold",true),model=fitZ(reference),result=inspectZ(value,model,threshold);flag=result.flag;
        byId("centre-label").textContent="reference mean";byId("spread-label").textContent="reference population SD";byId("centre-result").textContent=formatNumber(model.mean);byId("spread-result").textContent=formatNumber(model.sd);
        byId("score-note").textContent="Signed z-score: "+formatNumber(result.z)+". Rule: abs(z) > "+formatNumber(threshold)+".";
        byId("bounds-note").textContent=model.sd===0?"No z-score boundaries are used because reference spread is zero.":"Inclusive no-flag interval: mean ± k × SD. Boundary equality is not flagged.";
    }else{
        const model=fitIQR(reference,readNumber("iqr-factor",true));flag=inspectIQR(value,model).flag;
        byId("centre-label").textContent="lower quartile Q1";byId("spread-label").textContent="interquartile range";byId("centre-result").textContent=formatNumber(model.q1);byId("spread-result").textContent=formatNumber(model.iqr);
        byId("score-note").textContent="Q3: "+formatNumber(model.q3)+". Quartiles use sorted halves, excluding the odd middle item.";
        byId("bounds-note").textContent="Lower fence: "+formatNumber(model.lower)+"; upper fence: "+formatNumber(model.upper)+". Strictly outside is flagged; equality is not.";
    }
    byId("flag-result").textContent=flag===null?"Undefined":flag?"Flag":"No flag";
    byId("detector-note").textContent=flag===null?"Reference spread is zero under this method. Review the baseline; no normal/anomalous classification was made.":"The query was compared with a separately fitted reference. A flag identifies a rule departure, not its cause or a confirmed actual label.";
    byId("detector-result").hidden=false;byId("detector-status").textContent="Calculated using "+reference.length+" reference values. Match the method, reference, query and parameter with Python.";save();
}catch(error){byId("detector-error").textContent=error.message;byId("detector-status").textContent="No result calculated. Correct the inputs and retry.";}});
byId("evaluate-cases").addEventListener("click",()=>{clearEvaluation();try{
    const result=evaluateSet([18,18,22,22],labelledCases,readNumber("evaluation-threshold",true));
    result.rows.forEach(row=>addRow("case-rows",[row.name,row.value,formatNumber(row.z),row.flag?"Yes":"No",row.actual?"Yes":"No",row.outcome]));
    byId("counts-note").textContent=Object.entries(result.counts).map(([name,count])=>name+"="+count).join(" · ");
    Object.entries(result.metrics).forEach(([name,value])=>addRow("metric-rows",[name.replaceAll("_"," "),formatNumber(value)]));
    byId("evaluation-result").hidden=false;byId("evaluation-status").textContent="Eight fictional cases evaluated with a separate fixed reference. Changing thresholds here is practice/tuning, not a new independent final test.";save();
}catch(error){byId("evaluation-error").textContent=error.message;byId("evaluation-status").textContent="No report calculated. Correct the threshold and retry.";}});

/* PYTHON_RUNNER */
