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
const authoringEnabled=!$("editor-mode").hidden;
let editorKind="routine",steps=[],textDraft="",editorBusy=false,editorReady=false,editorDirty=false;
let chatGeneration=0,chatLoading=false,chatSending=false,chatHistory={};
const editorControls=["editor-load","editor-system","editor-import","editor-add","editor-save","editor-validate"];
function editorRoute(){return editorKind==="prompt"?"prompt-editor":"editor"}
function editorMessage(message){$("editor-message").textContent=message}
function editorButtons(){
  for(const id of editorControls)$(id).disabled=editorBusy||!editorReady;
  $("editor-load").disabled=editorBusy||!token;
  $("connect").disabled=editorBusy||submitting||chatSending;
  $("editor-kind").disabled=editorBusy||chatSending;
  $("editor-validate").disabled=editorBusy||!editorReady||editorDirty;
  $("editor-system").hidden=editorKind==="prompt";
  $("editor-add").hidden=editorKind==="prompt";
  $("editor-validate").hidden=editorKind==="prompt";
}
function editValue(value,dirty){
  if(editorKind==="prompt"){
    if(typeof value!=="string")throw Error("Expected text");
    textDraft=value;
  }else{
    if(!Array.isArray(value)||!value.every(v=>typeof v==="string"))throw Error("Expected an ordered JSON array of CS strings");
    steps=value.slice();
  }
  editorDirty=dirty;renderEditor();
}
function renderEditor(){
  const list=$("editor-steps"), isPrompt=editorKind==="prompt";
  list.hidden=isPrompt;$("editor-text").hidden=!isPrompt;
  $("editor-symbol").textContent=isPrompt?"#P:coder.draft":"&R:coder.draft";
  $("editor-text").value=textDraft;$("editor-text").disabled=editorBusy;
  list.replaceChildren();
  if(!isPrompt)steps.forEach((value,i)=>{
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
      button.onclick=()=>{action();editorDirty=true;renderEditor()};
      row.append(button);
    }
    list.append(row);
  });
  editorButtons();
}
async function editorLoad(){
  if(!editorEnabled||editorBusy||!token)return;
  if(editorDirty&&!confirm("Discard unsaved changes?"))return;
  editorBusy=true;editorReady=false;renderEditor();
  try{
    editValue(await api(editorRoute()+"/draft"),false);
    editorReady=true;editorMessage("Saved draft loaded.");
  }catch(e){editorMessage(e.message)}
  finally{editorBusy=false;renderEditor();await chatRefresh()}
}
function historyRows(){
  return Object.keys(chatHistory).sort((a,b)=>Number(a)-Number(b)).map(key=>chatHistory[key]);
}
function renderChat(){
  const container=$("chat-history");
  container.replaceChildren();
  for(const row of historyRows()){
    for(const [label,value] of [["You",row.prompt],["Coder",row.response]]){
      const entry=document.createElement("div"), heading=document.createElement("strong"), body=document.createElement("pre");
      heading.textContent=label;body.textContent=value;
      entry.append(heading,body);container.append(entry);
    }
  }
}
async function chatRefresh(){
  if(!authoringEnabled||!token||chatLoading||chatSending)return;
  const g=chatGeneration, route=editorRoute()+"/chat/";
  chatLoading=true;
  try{
    const status=await api(route+"status");
    const history=await api(route+"history");
    if(g!==chatGeneration)return;
    chatHistory=history;renderChat();
    $("chat-status").textContent=status;
    $("chat-send").disabled=status==="queued"||status==="running";
  }catch(e){if(g===chatGeneration){$("chat-status").textContent=e.message;$("chat-send").disabled=true}}
  finally{chatLoading=false}
}
if(editorEnabled){
  $("editor-load").onclick=editorLoad;
  $("editor-text").oninput=()=>{textDraft=$("editor-text").value;editorDirty=true;editorButtons()};
  $("editor-add").onclick=()=>{steps.push("");editorDirty=true;renderEditor();$("editor-steps").lastElementChild?.firstElementChild?.focus()};
  $("editor-kind").onchange=async()=>{
    if(editorBusy||chatSending||editorDirty&&!confirm("Discard unsaved changes?")){
      $("editor-kind").value=editorKind;return
    }
    editorKind=$("editor-kind").value;editorDirty=false;editorReady=false;
    steps=[];textDraft="";chatHistory={};++chatGeneration;renderEditor();renderChat();
    $("chat-symbol").textContent="$Q:coder:"+editorKind+":ch";
    $("chat-message").value="";$("chat-send").disabled=true;
    await editorLoad();await chatRefresh();
  };
  $("editor-system").onclick=async()=>{
    if(editorBusy||editorKind==="prompt")return;
    if(editorDirty&&!confirm("Replace unsaved changes?"))return;
    const name=flow().name;
    editorBusy=true;renderEditor();
    try{editValue(await api("editor/system/"+name),true);editorMessage("System routine copied to the editor. Save to persist a User draft.")}
    catch(e){editorMessage(e.message)}
    finally{editorBusy=false;renderEditor()}
  };
  $("editor-import").onclick=()=>{
    if(editorDirty&&!confirm("Replace unsaved changes?"))return;
    const rows=historyRows(), result=rows.length?rows[rows.length-1].response:$("result").textContent;
    try{editValue(editorKind==="prompt"?result:JSON.parse(result),true);editorMessage("Result loaded as a draft.")}
    catch(e){editorMessage("Routine result must be a JSON array of CS strings.")}
  };
  $("editor-save").onclick=async()=>{
    if(editorBusy)return;
    const route=editorRoute(), value=editorKind==="prompt"?textDraft:steps.slice();
    if(Array.isArray(value)&&value.some(v=>!v.trim()||/[\r\n\x00]/.test(v))){editorMessage("Each step must be one nonempty CS line.");return}
    editorBusy=true;renderEditor();editorMessage("Saving through TER…");
    try{
      const state=await api(route+"/status");
      if(state==="saving"||state==="queued"||(!directEvents&&await api(route+"/save")===true))throw Error("A save is already pending.");
      await api(route+"/draft",value);
      await api(route+"/save",directEvents?"queued":true);
      const deadline=Date.now()+15000;
      let saved=false;
      while(Date.now()<deadline){
        const status=await api(route+"/status"), pending=directEvents?status==="queued":await api(route+"/save");
        if(status==="saved"&&pending===false){
          const stored=await api(route+"/draft");
          if(JSON.stringify(stored)===JSON.stringify(value)){saved=true;break}
        }
        await new Promise(resolve=>setTimeout(resolve,200));
      }
      if(!saved)throw Error("Save not confirmed. Inspect STATE and reload before retrying.");
      editorDirty=false;editorMessage("Draft saved in User LIB. Not admitted for execution.");
    }catch(e){editorMessage(e.message)}
    finally{editorBusy=false;renderEditor()}
  };
  $("editor-validate").onclick=async()=>{
    if(editorBusy||editorDirty||editorKind!=="routine")return;
    editorBusy=true;renderEditor();
    try{const count=await api("editor/validate");editorMessage(count+" registered CS steps validated. No execution or permission granted.")}
    catch(e){editorMessage("Validation rejected: "+e.message)}
    finally{editorBusy=false;renderEditor()}
  };
  if(authoringEnabled){
    $("chat-symbol").textContent="$Q:coder:routine:ch";
    $("chat-send").onclick=async()=>{
      if(chatSending||!token)return;
      const message=$("chat-message").value,route=editorRoute()+"/chat/";
      if(!message.trim())return;
      chatSending=true;$("chat-send").disabled=true;editorButtons();
      try{
        const status=await api(route+"status");
        if(status==="queued"||status==="running")throw Error("Chat turn already active");
        await api(route+"message",message);await api(route+"run","queued");
        $("chat-message").value="";$("chat-status").textContent="queued";
      }catch(e){$("chat-status").textContent=e.message}
      finally{chatSending=false;editorButtons();await chatRefresh()}
    };
    setInterval(chatRefresh,1000);
  }
  renderEditor();
}

if(!$("jeeves-chat").hidden){
  const route="jeeves/chat/";
  let loading=false,sending=false;
  async function jeevesRefresh(){
    if(!token||loading||sending)return;
    const credential=token;
    loading=true;
    try{
      const status=await api(route+"status"), history=await api(route+"history");
      if(token!==credential)return;
      const container=$("jeeves-history");container.replaceChildren();
      for(const key of Object.keys(history).sort((a,b)=>Number(a)-Number(b))){
        const row=history[key];
        for(const [label,value] of [["You",row.prompt],["Jeeves",row.response]]){
          const entry=document.createElement("div"), heading=document.createElement("strong"), body=document.createElement("pre");
          heading.textContent=label;body.textContent=value;entry.append(heading,body);container.append(entry);
        }
      }
      $("jeeves-status").textContent=status;
      $("jeeves-send").disabled=status==="queued"||status==="running";
    }catch(e){$("jeeves-status").textContent=e.message;$("jeeves-send").disabled=true}
    finally{loading=false}
  }
  $("jeeves-send").onclick=async()=>{
    if(sending||loading||!token)return;
    const message=$("jeeves-message").value;
    if(!message.trim())return;
    sending=true;$("jeeves-send").disabled=true;$("connect").disabled=true;
    try{
      const status=await api(route+"status");
      if(status==="queued"||status==="running")throw Error("Jeeves turn already active");
      await api(route+"message",message);await api(route+"run","queued");
      $("jeeves-message").value="";$("jeeves-status").textContent="queued";
    }catch(e){$("jeeves-status").textContent=e.message}
    finally{sending=false;$("connect").disabled=false;await jeevesRefresh()}
  };
  setInterval(jeevesRefresh,1000);
}
