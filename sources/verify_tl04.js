"use strict";
// DOM mocks validate handlers and calculation parity; they do not render a page.
const fs=require("fs"),vm=require("vm"),assert=require("assert/strict"),path=require("path");
const fixture=JSON.parse(fs.readFileSync(path.join(__dirname,".verification/tl04_fixture.json"),"utf8"));
class Element{
    constructor(spec={tag:"div",attrs:{},text:""}){this.tagName=spec.tag;this.attrs=spec.attrs;this.id=spec.attrs.id;this.dataset={};Object.entries(spec.attrs).forEach(([key,value])=>{if(key.startsWith("data-"))this.dataset[key.slice(5)]=value;});this.value=spec.tag==="textarea"?spec.text:spec.attrs.value||"";this._text=spec.text;this.children=[];this.events={};this.checked=false;this.disabled="disabled" in spec.attrs;this.hidden="hidden" in spec.attrs;}
    set textContent(value){this._text=String(value);this.children=[];}
    get textContent(){return this._text;}
    addEventListener(name,handler){(this.events[name]??=[]).push(handler);}
    emit(name,event={}){for(const handler of this.events[name]||[])handler({currentTarget:this,...event});}
    appendChild(child){this.children.push(child);return child;}
    remove(){}
    click(){this.emit("click");}
    setRangeText(text,start,end){this.value=this.value.slice(0,start)+text+this.value.slice(end);}
}
function setup(seed={},blocked=false){
    const elements=fixture.elements.map(spec=>new Element(spec));
    const ids=Object.fromEntries(elements.filter(e=>e.id).map(e=>[e.id,e]));
    ids["example-choice"].value="collaborative_filter.py";
    const storage=new Map(Object.entries(seed)),downloads=[],blobs=new Map();let prints=0;
    const document={body:new Element(),getElementById:id=>{assert.ok(ids[id],"Missing ID: "+id);return ids[id];},
        querySelectorAll:selector=>elements.filter(e=>selector.startsWith("[")&&selector.slice(1,-1) in e.attrs),
        querySelector:selector=>{const match=/label\[for="([^"]+)"\]/.exec(selector);return match?elements.find(e=>e.tagName==="label"&&e.attrs.for===match[1]):null;},
        createElement:tag=>{const el=new Element({tag,attrs:{},text:""});if(tag==="a")el.click=()=>downloads.push({name:el.download,blob:blobs.get(el.href)});return el;}};
    const context={document,localStorage:{setItem:(key,value)=>{if(blocked)throw Error("Unavailable");storage.set(key,value);},getItem:key=>storage.get(key)||null,removeItem:key=>storage.delete(key)},Blob,
        URL:{createObjectURL:blob=>{const url="blob:"+blobs.size;blobs.set(url,blob);return url;},revokeObjectURL:()=>{}},
        setTimeout:()=>1,clearTimeout:()=>{},window:{print:()=>prints++},Worker:class{postMessage(){}terminate(){}}};
    vm.createContext(context);vm.runInContext(fixture.script,context);
    return {ids,context,storage,downloads,elements,get prints(){return prints;}};
}
const env=setup(),evaluate=code=>vm.runInContext(code,env.context);
new vm.Script(evaluate("pythonSource"));
for(const oracle of fixture.oracles){
    const result=JSON.parse(JSON.stringify(evaluate(`calculateRecommendations(${JSON.stringify(oracle.ada)},${JSON.stringify(oracle.preferences)},1,${oracle.weight})`)));
    assert.equal(result.selected[0]?.user||null,oracle.neighbor);
    assert.deepEqual(result.collaborative.map(row=>row.title),oracle.collaborative.map(row=>row.title));
    assert.deepEqual(result.hybrid.map(row=>row.title),oracle.hybrid.map(row=>row.title));
    result.collaborative.forEach((row,index)=>assert.ok(Math.abs(row.rating-oracle.collaborative[index].rating)<1e-12));
    result.hybrid.forEach((row,index)=>assert.ok(Math.abs(row.score-oracle.hybrid[index].score)<1e-12));
}
assert.equal(evaluate('blendSignals(null,0.75,1)'),0.75);
assert.equal(evaluate('blendSignals(0,0.75,0.5)'),0.375);
assert.equal(evaluate('blendSignals(null,null,0.5)'),null);
assert.equal(evaluate('calculateRecommendations({"Python Basics":5,"AI Concepts":4},[2,1,0],2,0.5).rows.find(row=>row.title==="Python Practice").rating'),4.4);
assert.equal(evaluate('calculateRecommendations({"Python Basics":4,"AI Concepts":3},[2,1,0],1,0.5).selected[0].user'),"Chidi");
assert.equal(evaluate('calculateRecommendations({"Python Basics":4,"AI Concepts":5},[2,1,0],1,0.5).selected[0].user'),"Chidi");
// Force a genuine Bola/Chidi tie and verify first-insertion selection.
assert.equal(evaluate('(()=>{const old=otherRatings.Chidi;otherRatings.Chidi={...otherRatings.Bola};const chosen=calculateRecommendations({"Python Basics":5,"AI Concepts":4},[2,1,0],1,0.5).selected[0].user;otherRatings.Chidi=old;return chosen;})()'),"Bola");
// Per-item missing evidence must use available content even at weight zero.
assert.equal(evaluate('(()=>{const old=otherRatings.Bola["Python for AI"];delete otherRatings.Bola["Python for AI"];const row=calculateRecommendations({"Python Basics":5,"AI Concepts":4},[2,1,0],1,0).rows.find(row=>row.title==="Python for AI");otherRatings.Bola["Python for AI"]=old;return row.score;})()'),1);
// Weight only neighbours who actually rated this item in the extension.
assert.equal(evaluate('(()=>{const old=otherRatings.Bola["Python Practice"];delete otherRatings.Bola["Python Practice"];const row=calculateRecommendations({"Python Basics":5,"AI Concepts":4},[2,1,0],2,0.5).rows.find(row=>row.title==="Python Practice");otherRatings.Bola["Python Practice"]=old;return row.rating;})()'),5);
const {ids}=env;
ids.recommend.click();assert.equal(ids["recommendation-result"].hidden,false);assert.equal(ids["neighbor-rows"].children.length,3);assert.equal(ids["score-rows"].children.length,5);assert.equal(ids["collaborative-list"].children.length,3);
ids["ada-python"].value="4";ids["ada-python"].emit("input");assert.equal(ids["recommendation-result"].hidden,true);ids.recommend.click();assert.ok(ids["recommendation-status"].textContent.includes("Chidi"));assert.equal(ids["collaborative-list"].children.length,2);
for(const [id,value] of [["ada-python","0"],["ada-python","2.5"],["neighbor-count","4"],["weight-ai","-1"],["weight-python",""],["content-weight","1.1"]]){const previous=ids[id].value;ids[id].value=value;ids.recommend.click();assert.equal(ids["recommendation-result"].hidden,true);assert.ok(ids["explorer-error"].textContent);ids[id].value=previous;}
ids["ada-python"].value="";ids["ada-ai"].value="";ids.recommend.click();assert.equal(ids["collaborative-list"].children.length,0);assert.equal(ids["hybrid-list"].children.length,3);
["weight-python","weight-ai","weight-projects"].forEach(id=>ids[id].value="0");ids.recommend.click();assert.equal(ids["hybrid-list"].children.length,0);assert.ok(ids["hybrid-note"].textContent.includes("No positive"));
ids["code-editor"].value="print('my change')";ids["example-choice"].value="hybrid_recommender.py";ids["load-example"].click();assert.ok(ids["code-editor"].value.includes("def blend("));assert.equal(ids["undo-example"].disabled,false);ids["undo-example"].click();assert.equal(ids["code-editor"].value,"print('my change')");assert.equal(ids["undo-example"].disabled,true);
ids["example-choice"].value="factor_demo.py";ids["load-example"].click();assert.ok(ids["code-editor"].value.includes("for epoch in range(1000)"));
const before=ids["code-editor"].value;ids["example-choice"].value="__proto__";ids["load-example"].click();assert.equal(ids["code-editor"].value,before);ids["example-choice"].value="factor_demo.py";
ids["ratings-answer"].value="Unknown is different from dislike.";ids["ratings-answer"].emit("input");env.elements.find(el=>el.dataset.complete==="ratings").checked=true;env.elements.find(el=>el.dataset.complete==="ratings").emit("change");assert.equal(ids.progress.value,1);
const restored=setup(Object.fromEntries(env.storage));assert.equal(restored.ids["ratings-answer"].value,ids["ratings-answer"].value);assert.equal(restored.ids["code-editor"].value,ids["code-editor"].value);assert.equal(restored.ids.progress.value,1);assert.equal(restored.ids["weight-ai"].value,"0");assert.equal(restored.ids["example-choice"].value,"factor_demo.py");assert.equal(restored.ids["undo-example"].disabled,true);
const unavailable=setup({},true);assert.ok(unavailable.ids["save-status"].textContent.includes("unavailable"));unavailable.ids["ratings-answer"].emit("input");
ids["download-code"].click();env.elements.find(el=>"data-export" in el.attrs).click();env.elements.find(el=>"data-print" in el.attrs).click();assert.equal(env.prints,1);
(async()=>{const codeDownload=env.downloads.find(row=>row.name==="my_session_04.py");assert.equal(await codeDownload.blob.text(),ids["code-editor"].value+"\n");const answerDownload=env.downloads.find(row=>row.name==="session-04-my-answers.txt");const answerText=await answerDownload.blob.text();assert.ok(answerText.includes("Unknown is different from dislike."));assert.ok(answerText.includes("for epoch in range(1000)"));assert.ok(answerText.includes("[Blank / unknown]"));console.log(`PASS: ${fixture.oracles.length} Python/JS parity cases, weighted extension, ties, validation, rendering into DOM mocks, example loading/Undo, persistence, progress and exports. No visual/browser-runtime claim.`);})().catch(error=>{console.error(error);process.exitCode=1;});
