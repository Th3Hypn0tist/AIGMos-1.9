"use strict";
const $=id=>document.getElementById(id);
const directEvents=document.body.dataset.direct==="true";
let token="", submitting=false, polling=false, loading=false, generation=0;
function flow(){
  const o=$("routine").selectedOptions[0];
  return {name:o.value,prefix:o.dataset.prefix,result:o.dataset.result,output:o.dataset.output};
}
async function api(path, value){
  const options={headers:{Authorization:"Bearer "+token}};
  if(value!==undefined){options.method="POST";options.headers["Content-Type"]="application/json";options.body=JSON.stringify(value)}
  const response=await fetch("/rest/"+path,options);
  if(!response.ok)throw Error("REST "+response.status+" — "+path);
  return response.status===204?null:response.json();
}
function error(e){$("error").textContent=e?String(e.message||e):""}
async function refresh(){
  if(!token||polling||loading||submitting)return;
  polling=true;
  const f=flow(), g=generation;
  try{
    const status=await api(f.prefix+"status");
    const pending=directEvents?status==="queued":await api(f.prefix+"run");
    if(g!==generation||submitting)return;
    const busy=status==="running"||pending===true;
    $("status").textContent=busy?"Running":status;
    $("run").disabled=busy;
    if(status==="complete"&&!busy){
      const result=await api(f.result);
      if(g===generation&&!submitting)$("result").textContent=result;
    }
  }catch(e){if(g===generation){error(e);$("run").disabled=true;$("status").textContent="Disconnected"}}
  finally{polling=false}
}
async function loadFlow(){
  const f=flow(), g=++generation;
  $("output").textContent=f.output;
  $("result").textContent="No result.";
  $("run").disabled=true;
  $("task").value="";$("evidence").value="";
  if(!token)return;
  loading=true;
  try{
    const task=await api(f.prefix+"task");
    const evidence=await api(f.prefix+"evidence");
    if(g!==generation)return;
    $("task").value=task;$("evidence").value=evidence;
  }catch(e){if(g===generation)error(e)}
  finally{if(g===generation){loading=false;await refresh()}}
}
$("connect").onclick=async()=>{if(submitting||(editorEnabled&&editorBusy))return;token=$("token").value.trim();error("");await loadFlow();if(editorEnabled)await editorLoad()};
$("routine").onchange=()=>{error("");loadFlow()};
$("run").onclick=async()=>{
  if(submitting||loading||!token)return;
  const f=flow(), task=$("task").value, evidence=$("evidence").value;
  if(!task.trim()||!evidence.trim()){error("Task and evidence required");return}
  submitting=true;$("run").disabled=true;$("routine").disabled=true;$("connect").disabled=true;error("");
  try{
    await api(f.prefix+"task",task);
    await api(f.prefix+"evidence",evidence);
    await api(f.prefix+"run",directEvents?"queued":true);
    $("result").textContent="Waiting for STATE publication…";
  }catch(e){error(e)}finally{
    submitting=false;$("routine").disabled=false;$("connect").disabled=false;await refresh()
  }
};
$("output").textContent=flow().output;
setInterval(refresh,1000);

const editorEnabled=!$("editor").hidden;
let steps=[], editorBusy=false, editorReady=false, editorDirty=false;
const editorControls=["editor-load","editor-system","editor-import","editor-add","editor-save","editor-validate"];
function editorMessage(message){$("editor-message").textContent=message}
function editorButtons(){
  for(const id of editorControls)$(id).disabled=editorBusy||!editorReady;
  $("editor-load").disabled=editorBusy||!token;
  $("connect").disabled=editorBusy||submitting;
  $("editor-validate").disabled=editorBusy||!editorReady||editorDirty;
}
function editSteps(value,dirty){
  if(!Array.isArray(value)||!value.every(v=>typeof v==="string"))throw Error("Expected an ordered JSON array of CS strings");
  steps=value.slice();editorDirty=dirty;renderSteps();
}
function renderSteps(){
  const list=$("editor-steps");
  list.replaceChildren();
  steps.forEach((value,i)=>{
    const row=document.createElement("li"), input=document.createElement("input");
    input.value=value;input.placeholder="CS command";input.disabled=editorBusy;
    input.setAttribute("aria-label","Step "+(i+1));
    input.oninput=()=>{steps[i]=input.value;editorDirty=true;editorButtons()};
    row.append(input);
    for(const [label,action,disabled] of [
      ["↑",()=>{[steps[i-1],steps[i]]=[steps[i],steps[i-1]]},i===0],
      ["↓",()=>{[steps[i+1],steps[i]]=[steps[i],steps[i+1]]},i===steps.length-1],
      ["Remove",()=>steps.splice(i,1),false]
    ]){
      const button=document.createElement("button");
      button.type="button";button.textContent=label;button.disabled=editorBusy||disabled;
      button.setAttribute("aria-label",label==="↑"?"Move step up":label==="↓"?"Move step down":"Remove step");
      button.onclick=()=>{action();editorDirty=true;renderSteps()};
      row.append(button);
    }
    list.append(row);
  });
  editorButtons();
}
async function editorLoad(){
  if(!editorEnabled||editorBusy||!token)return;
  if(editorDirty&&!confirm("Discard unsaved routine changes?"))return;
  editorBusy=true;editorReady=false;renderSteps();
  try{
    editSteps(await api("editor/draft"),false);
    editorReady=true;editorMessage("Saved draft loaded.");
  }catch(e){editorMessage(e.message)}
  finally{editorBusy=false;renderSteps()}
}
if(editorEnabled){
  $("editor-load").onclick=editorLoad;
  $("editor-add").onclick=()=>{steps.push("");editorDirty=true;renderSteps();$("editor-steps").lastElementChild?.firstElementChild?.focus()};
  $("editor-system").onclick=async()=>{
    if(editorBusy)return;
    if(editorDirty&&!confirm("Replace unsaved routine changes?"))return;
    const name=flow().name;
    editorBusy=true;renderSteps();
    try{editSteps(await api("editor/system/"+name),true);editorMessage("System routine copied to the editor. Save to persist a User draft.")}
    catch(e){editorMessage(e.message)}
    finally{editorBusy=false;renderSteps()}
  };
  $("editor-import").onclick=()=>{
    if(editorDirty&&!confirm("Replace unsaved routine changes?"))return;
    try{editSteps(JSON.parse($("result").textContent),true);editorMessage("Generated JSON loaded as a draft.")}
    catch(e){editorMessage("The selected result must be a JSON array of CS strings.")}
  };
  $("editor-save").onclick=async()=>{
    if(editorBusy)return;
    const value=steps.slice();
    if(value.some(v=>!v.trim()||/[\r\n\x00]/.test(v))){editorMessage("Each step must be one nonempty CS line.");return}
    editorBusy=true;renderSteps();editorMessage("Saving through TER…");
    try{
      const state=await api("editor/status");
      if(state==="saving"||state==="queued"||(!directEvents&&await api("editor/save")===true))throw Error("A save is already pending.");
      await api("editor/draft",value);
      await api("editor/save",directEvents?"queued":true);
      const deadline=Date.now()+15000;
      let saved=false;
      while(Date.now()<deadline){
        const status=await api("editor/status");
        const pending=directEvents?status==="queued":await api("editor/save");
        if(status==="saved"&&pending===false){
          const stored=await api("editor/draft");
          if(JSON.stringify(stored)===JSON.stringify(value)){saved=true;break}
        }
        await new Promise(resolve=>setTimeout(resolve,200));
      }
      if(!saved)throw Error("Save not confirmed. Inspect STATE and reload before retrying.");
      editorDirty=false;editorMessage("Draft saved in User LIB. Not admitted for execution.");
    }catch(e){editorMessage(e.message)}
    finally{editorBusy=false;renderSteps()}
  };
  $("editor-validate").onclick=async()=>{
    if(editorBusy||editorDirty)return;
    editorBusy=true;renderSteps();
    try{const count=await api("editor/validate");editorMessage(count+" registered CS steps validated. No execution or permission granted.")}
    catch(e){editorMessage("Validation rejected: "+e.message)}
    finally{editorBusy=false;renderSteps()}
  };
  editorButtons();
}
