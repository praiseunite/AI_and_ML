"use strict";
// Handler checks only: this does not create a real browser or render CSS.
const vm=require("vm"),assert=require("assert/strict");
class Element{
    constructor(spec={tag:"div",attrs:{},text:""}){this.tagName=spec.tag;this.attrs=spec.attrs;this.id=spec.attrs.id;this.dataset={};Object.entries(spec.attrs).forEach(([key,value])=>{if(key.startsWith("data-"))this.dataset[key.slice(5)]=value;});this.value=spec.tag==="textarea"?spec.text:spec.attrs.value||"";this._text=spec.text;this.children=[];this.events={};this.checked=false;this.disabled="disabled" in spec.attrs;this.hidden="hidden" in spec.attrs;}
    set textContent(value){this._text=String(value);this.children=[];}
    get textContent(){return this._text;}
    addEventListener(name,handler){(this.events[name]??=[]).push(handler);}
    emit(name,event={}){for(const handler of this.events[name]||[])handler({currentTarget:this,...event});}
    appendChild(child){this.children.push(child);return child;}
    setAttribute(name,value){this.attrs[name]=String(value);}
    remove(){}
    click(){this.emit("click");}
    setRangeText(text,start,end){this.value=this.value.slice(0,start)+text+this.value.slice(end);}
}
function setup(fixture,defaults={},seed={},blocked=false){
    const elements=fixture.elements.map(spec=>new Element(spec)),ids=Object.fromEntries(elements.filter(e=>e.id).map(e=>[e.id,e]));Object.entries(defaults).forEach(([id,value])=>ids[id].value=value);
    const storage=new Map(Object.entries(seed)),downloads=[],blobs=new Map();let prints=0;
    const document={body:new Element(),getElementById:id=>{assert.ok(ids[id],"Missing ID: "+id);return ids[id];},querySelectorAll:selector=>elements.filter(e=>selector.startsWith("[")&&selector.slice(1,-1) in e.attrs),querySelector:selector=>{const match=/label\[for="([^"]+)"\]/.exec(selector);return match?elements.find(e=>e.tagName==="label"&&e.attrs.for===match[1]):null;},createElement:tag=>{const el=new Element({tag,attrs:{},text:""});if(tag==="a")el.click=()=>downloads.push({name:el.download,blob:blobs.get(el.href)});return el;}};
    document.createElementNS=(namespace,tag)=>new Element({tag,attrs:{},text:""});
    const context={document,localStorage:{setItem:(key,value)=>{if(blocked)throw Error("Unavailable");storage.set(key,value);},getItem:key=>storage.get(key)||null,removeItem:key=>storage.delete(key)},Blob,URL:{createObjectURL:blob=>{const url="blob:"+blobs.size;blobs.set(url,blob);return url;},revokeObjectURL:()=>{}},setTimeout:()=>1,clearTimeout:()=>{},window:{print:()=>prints++},Worker:class{postMessage(){}terminate(){}}};
    vm.createContext(context);vm.runInContext(fixture.script,context);return {ids,context,storage,downloads,elements,get prints(){return prints;}};
}
module.exports={setup};
