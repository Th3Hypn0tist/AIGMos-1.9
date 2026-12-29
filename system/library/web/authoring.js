import { mountPanelLayout, normalizePanelLayout } from '/lib/webengine/core/panel-layout.js';
import pages from '/authoring-data.js';
import { capture, requestJSON } from '/lib/webengine/diagnostics.js';
import { mountDefinitionEditor, commandArguments } from '/lib/webengine/definition-editor.js';
const app = document.getElementById('app');
const make = (tag, text, cls) => {
  const x = document.createElement(tag); if (text) x.textContent = text;
  if (cls) x.className = cls; return x;
};
const header = make('header', '', 'authoring-header');
header.append(make('strong','AIGMos / Studio'),make('span','Local authoring'));
const nav = make('nav','','authoring-nav');
const host = make('section','','authoring-host');
app.append(header,nav,host);
const tabs = new Map(), states = new Map();
for (const page of pages) {
  const button = make('button',page.title,'wg-button'); nav.append(button); tabs.set(page.id,button);
  button.addEventListener('click',()=>open(page));
}
async function request(page, value, write=false, suffix='') {
  const response = await requestJSON('/rest/document/'+encodeURIComponent(page.id)+suffix, write ?
    {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(value),cache:'no-store'} :
    {cache:'no-store'});
  return response === null ? undefined : response;
}
function open(page) {
  if (states.has(page.id)) {
    host.replaceChildren(states.get(page.id).root);
  } else {
    const root=make('div','','authoring-page');root.dataset.module=page.id;
    const caption=make('div','','authoring-caption');
    caption.append(make('h1',page.title), make('code',page.target));
    root.append(caption);
    const geometry=make('div','','authoring-geometry');
    root.append(geometry);
    const slots=mountPanelLayout(document,geometry,normalizePanelLayout(page.layout,page.panels.map(id=>({id}))));
    const options={title:page.title,fixed:page.target,operations:{
      edit:()=>request(page),save:(_name,value)=>request(page,value,true)}};
    const roots={chat:'#BOT',role:'#ROLE',alias:'Q',routine:'&',prompt:'#P',tool:'#T',mcp:'#MCP',memory:'$studio:memory'};
    const sharedMemory=page.mode==='memory'&&page.target==='#BOT:SM';
    if(page.target===roots[page.mode]||sharedMemory){
      const item=name=>'/item-'+Array.from(name,c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join('');
      delete options.fixed;
      options.operations.list=()=>request(page,undefined,false,'/list');
      options.operations.edit=name=>request(page,undefined,false,item(name));
      options.operations.save=(name,value)=>request(page,value,true,item(name));
      options.hierarchy=sharedMemory||!['chat','alias','memory'].includes(page.mode);
      options.maxName=256;
      options.validateName=name=>{
        if(sharedMemory)return name==='#'||(/^[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)*$/.test(name)&&name.split(':').every(part=>part.length<=64));
        if(page.mode==='alias'||/^system(?:[:.]|$)/i.test(name))return false;
        if(page.mode==='routine')return /^(?:&|#R:)[A-Za-z0-9_]+(?:[.:][A-Za-z0-9_]+)*$/.test(name);
        if(['chat','memory'].includes(page.mode))return /^[A-Za-z0-9_-]{1,64}$/.test(name);
        if(page.mode==='mcp')return /^[A-Za-z0-9_-]+:[A-Za-z0-9_-]+$/.test(name);
        if(page.mode==='tool')return /^[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)*$/.test(name);
        return /^[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)*(?:\.[A-Za-z0-9_-]+)*$/.test(name);
      };
      if(page.mode!=='alias')options.operations.delete=name=>request(page,{},true,item(name)+'/delete');
      else options.modelChoices=(name,draft)=>{if(!/^[A-Za-z0-9_-]+$/.test(draft.provider??''))throw Error('Select a provider alias in the draft');return request(page,undefined,false,item(name)+'/models-'+draft.provider);};
      if(['routine','prompt'].includes(page.mode)){options.format=value=>value;options.parse=text=>text;}
      if(page.mode==='memory')options.parse=text=>JSON.parse(text);
      if(page.mode==='mcp')options.discover=name=>request(page,{},true,item(name)+'/discover');
      if(page.mode==='tool')options.mapping={...commandArguments,choices:()=>request(page,undefined,false,'/commands')};
    }else if(['routine','prompt','layout'].includes(page.mode)){
      options.format=value=>value;options.parse=text=>text;
    }else if(page.mode==='memory'){
      options.parse=text=>JSON.parse(text);
    }else if(page.mode==='mcp'){
      options.discover=()=>request(page,{},true,'/discover');
    }else if(page.mode==='tool'){
      options.mapping=commandArguments;
    }
    if(page.mode==='routine'){options.array=true;options.routine=true;options.entityScopes=page.target==='&';}
    if(page.mode==='chat'&&page.target==='#BOT'){
      options.deleteMessage=name=>'Delete #BOT:'+name+' from the chat inventory? History, prompts, routines and MCP definitions are retained. Active or dependent bindings must be resolved first.';
      const panel=caption, label=make('label','System prompt');
      const bot=make('select','','wg-select'), picker=make('select','','wg-select');
      const status=make('p','','authoring-secondary');
      const suffix=()=>'/item-'+Array.from(bot.value,c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join('')+'/system-prompts';
      async function loadPrompts(){
        picker.disabled=true;
        if(!bot.value)return;
        try{
          const data=await request(page,undefined,false,suffix());
          picker.replaceChildren(new Option('No system prompt',''),...data.items.map(ref=>new Option(ref,ref)));
          if(data.active&&!data.items.includes(data.active))picker.append(new Option(data.active+' (missing)',data.active));
          picker.value=data.active;picker.disabled=false;status.textContent='';
        }catch(error){capture(error,'Studio');status.textContent=error.message;}
      }
      async function refreshBots(){
        try{
          const rows=await request(page,undefined,false,'/list'), previous=bot.value;
          bot.replaceChildren(new Option('Select BOT',''),...rows.map(row=>new Option(row.name,row.name)));
          if(rows.some(row=>row.name===previous))bot.value=previous;
          await loadPrompts();
        }catch(error){capture(error,'Studio');status.textContent=error.message;}
      }
      bot.setAttribute('aria-label','BOT');picker.setAttribute('aria-label','System prompt');
      label.append(bot,picker);panel.append(label,status);
      bot.onchange=loadPrompts;
      picker.onchange=async()=>{picker.disabled=true;try{await request(page,picker.value,true,suffix());}
        catch(error){capture(error,'Studio');status.textContent=error.message;}finally{await loadPrompts();}};
      const save=options.operations.save, remove=options.operations.delete;
      options.operations.save=async(...args)=>{await save(...args);await refreshBots();};
      options.operations.delete=async(...args)=>{await remove(...args);await refreshBots();};
      refreshBots();
    }
    mountDefinitionEditor(slots.get(page.body),options);
    for(const [id,slot] of slots) if(id!==page.body) {
      slot.classList.add('authoring-secondary');
      if(id.endsWith('status')||id==='status') slot.append(make('span',page.title));
      else if(id==='tree') slot.append(make('span','Selected layout'),make('code',page.target));
      else if(id==='inspector') slot.append(make('span','Validated on save'));
      else if(id==='help') slot.append(make('span','Saved as draft; publication is separate.'));
    }
    states.set(page.id,{root});host.replaceChildren(root);
  }
  for(const [id,button] of tabs) button.setAttribute('aria-current',id===page.id?'page':'false');
}
if(pages.length)open(pages[0]);
