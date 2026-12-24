"use strict";
const $=id=>document.getElementById(id);
let token="", submitting=false, polling=false;
async function api(path, value){
  const options={headers:{Authorization:"Bearer "+token}};
  if(value!==undefined){options.method="POST";options.headers["Content-Type"]="application/json";options.body=JSON.stringify(value)}
  const response=await fetch("/rest/"+path,options);
  if(!response.ok)throw Error("REST "+response.status+" — "+path);
  return response.status===204?null:response.json();
}
function error(e){$("error").textContent=e?String(e.message||e):""}
async function refresh(){
  if(!token||polling)return;polling=true;
  try{
    const status=await api("status");
    const pending=await api("run");
    const busy=submitting||status==="running"||pending===true;
    $("status").textContent=busy?"Running":status;
    $("run").disabled=busy;
    if(status==="complete"&&!busy){$("result").textContent=await api("architecture")}
  }catch(e){error(e);$("run").disabled=true;$("status").textContent="Disconnected"}
  finally{polling=false}
}
$("connect").onclick=async()=>{token=$("token").value.trim();error("");await refresh()};
$("run").onclick=async()=>{
  if(submitting||!token)return;
  if(!$("task").value.trim()||!$("evidence").value.trim()){error("Task and evidence required");return}
  submitting=true;$("run").disabled=true;error("");
  try{
    await api("task",$("task").value);
    await api("evidence",$("evidence").value);
    await api("run",true);
    $("result").textContent="Waiting for STATE publication…";
  }catch(e){error(e)}finally{submitting=false;await refresh()}
};
setInterval(refresh,1000);
