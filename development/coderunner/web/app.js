"use strict";
const $=id=>document.getElementById(id);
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
    const pending=await api(f.prefix+"run");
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
$("connect").onclick=async()=>{if(submitting)return;token=$("token").value.trim();error("");await loadFlow()};
$("routine").onchange=()=>{error("");loadFlow()};
$("run").onclick=async()=>{
  if(submitting||loading||!token)return;
  const f=flow(), task=$("task").value, evidence=$("evidence").value;
  if(!task.trim()||!evidence.trim()){error("Task and evidence required");return}
  submitting=true;$("run").disabled=true;$("routine").disabled=true;$("connect").disabled=true;error("");
  try{
    await api(f.prefix+"task",task);
    await api(f.prefix+"evidence",evidence);
    await api(f.prefix+"run",true);
    $("result").textContent="Waiting for STATE publication…";
  }catch(e){error(e)}finally{
    submitting=false;$("routine").disabled=false;$("connect").disabled=false;await refresh()
  }
};
$("output").textContent=flow().output;
setInterval(refresh,1000);
