"use strict";
const byId=id=>document.getElementById(id);
const storageKey="aptech-ai-ml-tl04-v1";
const answerFields=Array.from(document.querySelectorAll("[data-answer]"));
const completions=Array.from(document.querySelectorAll("[data-complete]"));
const persisted=Array.from(document.querySelectorAll("[data-persist]"));
const examples=JSON.parse(byId("python-examples").textContent);
let canSave=true, undoCode=null;
function updateProgress(){const count=completions.filter(field=>field.checked).length;byId("progress").max=completions.length;byId("progress").value=count;byId("progress-label").textContent=count+" of "+completions.length+" activities marked complete";}
function state(){return {answers:Object.fromEntries(answerFields.map(field=>[field.dataset.answer,field.value])),completed:Object.fromEntries(completions.map(field=>[field.dataset.complete,field.checked])),inputs:Object.fromEntries(persisted.map(field=>[field.id,field.value])),code:byId("code-editor").value};}
function save(){updateProgress();if(!canSave)return;try{localStorage.setItem(storageKey,JSON.stringify(state()));byId("save-status").textContent="Saved in this browser. Export to keep a portable copy.";}catch(error){canSave=false;byId("save-status").textContent="Browser saving unavailable. Export before closing.";}}
try{const probe=storageKey+"-probe";localStorage.setItem(probe,"1");localStorage.removeItem(probe);const previous=JSON.parse(localStorage.getItem(storageKey)||"null");if(previous){answerFields.forEach(field=>{if(typeof previous.answers?.[field.dataset.answer]==="string")field.value=previous.answers[field.dataset.answer];});completions.forEach(field=>{field.checked=previous.completed?.[field.dataset.complete]===true;});persisted.forEach(field=>{if(typeof previous.inputs?.[field.id]==="string")field.value=previous.inputs[field.id];});if(typeof previous.code==="string")byId("code-editor").value=previous.code;}byId("save-status").textContent="Answers save in this browser. Export before changing devices.";}catch(error){canSave=false;byId("save-status").textContent="Browser saving unavailable. Export before closing.";}
[...answerFields,byId("code-editor")].forEach(field=>field.addEventListener("input",save));completions.forEach(field=>field.addEventListener("change",save));updateProgress();
function download(filename,content,type){const url=URL.createObjectURL(new Blob([content],{type}));const link=document.createElement("a");link.href=url;link.download=filename;document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
document.querySelectorAll("[data-export]").forEach(button=>button.addEventListener("click",()=>{const lines=["SESSION 4 — MY ANSWERS","Exported: "+new Date().toLocaleString(),""];answerFields.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push(label?label.textContent.trim():field.dataset.answer,field.value.trim()||"[Not answered]","");});lines.push("PYTHON EDITOR",byId("code-editor").value,"","EXPLORER INPUTS");persisted.forEach(field=>{const label=document.querySelector('label[for="'+field.id+'"]');lines.push((label?label.textContent.trim():field.id)+": "+(field.value||"[Blank / unknown]"));});lines.push("","Results are not saved as evidence automatically. Record your prediction and observed output in your answers.");download("session-04-my-answers.txt",lines.join("\n"),"text/plain;charset=utf-8");byId("export-status").textContent="Your answer download was requested. Keep it and share it when asked.";}));
document.querySelectorAll("[data-print]").forEach(button=>button.addEventListener("click",()=>window.print()));
byId("download-code").addEventListener("click",()=>download("my_session_04.py",byId("code-editor").value+"\n","text/x-python;charset=utf-8"));
byId("load-example").addEventListener("click",()=>{const name=byId("example-choice").value;if(!Object.prototype.hasOwnProperty.call(examples,name)){byId("example-status").textContent="Choose one of the three supplied examples.";return;}undoCode=byId("code-editor").value;byId("code-editor").value=examples[name];byId("undo-example").disabled=false;byId("example-status").textContent="Loaded "+name+". Your previous editor text is available with Undo. Predict the output before running.";save();});
byId("undo-example").addEventListener("click",()=>{if(undoCode===null)return;byId("code-editor").value=undoCode;undoCode=null;byId("undo-example").disabled=true;byId("example-status").textContent="Restored editor text from before the last example load. Download to keep a copy.";save();});

const catalogue=[
{title:"Python Basics",features:[1,0,1]},
{title:"AI Concepts",features:[0,1,0]},
{title:"Python for AI",features:[1,1,1]},
{title:"Web Design",features:[0,0,1]},
{title:"Python Practice",features:[1,0,0]}
];
const otherRatings={
Bola:{"Python Basics":5,"AI Concepts":4,"Python for AI":5,"Web Design":2,"Python Practice":4},
Chidi:{"Python Basics":4,"AI Concepts":4,"Python for AI":4,"Web Design":1,"Python Practice":5},
Dara:{"Python Basics":1,"AI Concepts":2,"Python for AI":2,"Web Design":5,"Python Practice":1}
};
const has=(object,key)=>Object.prototype.hasOwnProperty.call(object,key);
function compareUsers(first,second){let total=0,shared=0;for(const title of Object.keys(first)){if(has(second,title)){total+=Math.abs(first[title]-second[title]);shared++;}}const mean=shared===0?null:total/shared;return {shared,mean,similarity:shared<2?0:1/(1+mean)};}
function contentSignal(features,preferences){const total=preferences.reduce((sum,value)=>sum+value,0);return total===0?null:features.reduce((sum,value,index)=>sum+value*preferences[index],0)/total;}
function blendSignals(content,collaborative,weight){if(content===null)return collaborative;if(collaborative===null)return content;return weight*content+(1-weight)*collaborative;}
function calculateRecommendations(ada,preferences,maximum,contentWeight){
    const neighbors=Object.entries(otherRatings).map(([user,ratings],index)=>({user,index,...compareUsers(ada,ratings)}));
    const selected=neighbors.filter(row=>row.similarity>0).sort((a,b)=>b.similarity-a.similarity||a.index-b.index).slice(0,maximum);
    const rows=catalogue.map((book,index)=>{
        if(has(ada,book.title))return {title:book.title,index,rating:null,content:null,collaborative:null,score:null,reason:"Already rated"};
        let weighted=0,total=0;
        selected.forEach(neighbor=>{const ratings=otherRatings[neighbor.user];if(has(ratings,book.title)){weighted+=neighbor.similarity*ratings[book.title];total+=neighbor.similarity;}});
        const rating=total===0?null:weighted/total;
        const content=contentSignal(book.features,preferences);
        const collaborative=rating===null?null:(rating-1)/4;
        const score=blendSignals(content,collaborative,contentWeight);
        const reason=score===null?"Neither source available":score===0?"No positive hybrid score":content===null?"Collaborative fallback":collaborative===null?"Content fallback":"Both sources available";
        return {title:book.title,index,rating,content,collaborative,score,reason};
    });
    const collaborative=rows.filter(row=>row.rating!==null&&row.rating>1).sort((a,b)=>b.rating-a.rating||a.index-b.index).slice(0,3);
    const hybrid=rows.filter(row=>row.score!==null&&row.score>0).sort((a,b)=>b.score-a.score||a.index-b.index).slice(0,3);
    return {neighbors,selected,rows,collaborative,hybrid};
}
function clearRecommendations(){["neighbor-rows","score-rows","collaborative-list","hybrid-list"].forEach(id=>byId(id).textContent="");byId("recommendation-result").hidden=true;byId("explorer-error").textContent="";byId("recommendation-status").textContent="Inputs changed. Predict, then press Compare & recommend.";}
persisted.forEach(field=>{const handler=()=>{if(field.id!=="example-choice")clearRecommendations();save();};field.addEventListener("input",handler);field.addEventListener("change",handler);});
function numericInput(id,min,max,whole,allowBlank=false){const raw=byId(id).value.trim();if(raw===""&&allowBlank)return null;const value=Number(raw);if(raw===""||!Number.isFinite(value)||value<min||value>max||(whole&&!Number.isInteger(value)))throw Error("Check "+id.replaceAll("-"," ")+": enter "+(whole?"a whole number":"a number")+" from "+min+" to "+max+(allowBlank?", or leave it blank for unknown.":"."));return value;}
function display(value){return value===null?"Unknown":String(Math.round(value*1000)/1000);}
function addRow(id,values){const row=document.createElement("tr");values.forEach(value=>{const cell=document.createElement("td");cell.textContent=String(value);row.appendChild(cell);});byId(id).appendChild(row);}
byId("recommend").addEventListener("click",()=>{clearRecommendations();try{
    const ada={};const python=numericInput("ada-python",1,5,true,true),ai=numericInput("ada-ai",1,5,true,true);
    if(python!==null)ada["Python Basics"]=python;if(ai!==null)ada["AI Concepts"]=ai;
    const preferences=["weight-python","weight-ai","weight-projects"].map(id=>numericInput(id,0,5,true));
    const maximum=numericInput("neighbor-count",1,3,true),weight=numericInput("content-weight",0,1,false);
    const result=calculateRecommendations(ada,preferences,maximum,weight);
    result.neighbors.forEach(neighbor=>addRow("neighbor-rows",[neighbor.user,neighbor.shared,display(neighbor.mean),display(neighbor.similarity),neighbor.shared<2?"Insufficient overlap":result.selected.some(row=>row.user===neighbor.user)?"Selected":"Not selected"]));
    result.rows.forEach(row=>addRow("score-rows",[row.title,display(row.rating),display(row.content),display(row.collaborative),display(row.score),row.reason]));
    result.collaborative.forEach(row=>{const li=document.createElement("li");li.textContent=row.title+" — predicted rating: "+display(row.rating);byId("collaborative-list").appendChild(li);});
    result.hybrid.forEach(row=>{const li=document.createElement("li");li.textContent=row.title+" — hybrid score: "+display(row.score)+" ("+row.reason.toLowerCase()+")";byId("hybrid-list").appendChild(li);});
    byId("collaborative-note").textContent=result.collaborative.length===0?"No eligible collaborative candidates. Check overlap and available ratings.":"Predicted ratings are estimates, not Ada's observed responses.";
    byId("hybrid-note").textContent=result.hybrid.length===0?"No positive personalised matches. Add useful preferences or sufficient shared ratings.":"Blended scores do not give probabilities of enjoyment.";
    byId("recommendation-note").textContent=maximum===1?"One-neighbour mode matches the supplied Python core. Ties retain input order; a missing source uses the other source even at slider endpoints.":"Extension: ratings are similarity-weighted averages across selected neighbours with evidence for each item. This differs from the one-neighbour Python files. Ties retain input order; missing-source fallbacks still apply.";
    byId("recommendation-result").hidden=false;byId("recommendation-status").textContent="Selected "+result.selected.length+" neighbour(s): "+(result.selected.map(row=>row.user).join(", ")||"none")+". Displaying "+result.collaborative.length+" collaborative and "+result.hybrid.length+" hybrid suggestions.";save();
}catch(error){byId("explorer-error").textContent=error.message;byId("recommendation-status").textContent="No recommendations calculated. Correct the inputs and try again.";}});

/* PYTHON_RUNNER */
