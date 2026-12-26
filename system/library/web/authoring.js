import { mountPanelLayout, normalizePanelLayout } from '/lib/webengine/core/panel-layout.js';
import pages from '/authoring-data.js';
import { mountDefinitionEditor } from '/lib/webengine/definition-editor.js';
const app = document.getElementById('app');
const make = (tag, text, cls) => {
  const x = document.createElement(tag); if (text) x.textContent = text;
  if (cls) x.className = cls; return x;
};
const header = make('header', '', 'authoring-header');
header.append(make('strong','AIGMos / Studio'),make('span','Local authoring • draft only'));
const nav = make('nav','','authoring-nav');
const host = make('section','','authoring-host');
app.append(header,nav,host);
const tabs = new Map(), states = new Map();
for (const page of pages) {
  const button = make('button',page.title); nav.append(button); tabs.set(page.id,button);
  button.addEventListener('click',()=>open(page));
}
async function request(page, value, write=false, suffix='') {
  const r = await fetch('/rest/document/'+encodeURIComponent(page.id)+suffix, write ?
    {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(value),cache:'no-store'} :
    {cache:'no-store'});
  if (!r.ok) throw new Error('Request rejected ('+r.status+')');
  return r.status===204 ? undefined : r.json();
}
function open(page) {
  if (states.has(page.id)) {
    host.replaceChildren(states.get(page.id).root);
  } else {
    const root=make('div','','authoring-page');
    const caption=make('div','','authoring-caption');
    caption.append(make('h1',page.title), make('code',page.target));
    root.append(caption);
    const geometry=make('div','','authoring-geometry');
    root.append(geometry);
    const slots=mountPanelLayout(document,geometry,normalizePanelLayout(page.layout,page.panels.map(id=>({id}))));
    if(page.mode==='tool'||page.mode==='mcp'){
      const options={title:page.title,fixed:page.target,read:()=>request(page),
                     save:(_name,value)=>request(page,value,true)};
      if(page.mode==='mcp')options.discover=()=>request(page,{},true,'/discover');
      mountDefinitionEditor(slots.get(page.body),options);
      states.set(page.id,{root});host.replaceChildren(root);
      for(const [id,button] of tabs) button.setAttribute('aria-current',id===page.id?'page':'false');
      return;
    }
    const editor=make('textarea'); editor.spellcheck=false; editor.setAttribute('aria-label',page.title+' source');
    const controls=make('div','','authoring-controls');
    const load=make('button','Load'),save=make('button','Save'), status=make('span','Loading…');
    status.setAttribute('role','status');
    controls.append(load,save,status);
    slots.get(page.body).append(editor,controls);
    for(const [id,slot] of slots) if(id!==page.body) {
      slot.classList.add('authoring-secondary');
      if(id.endsWith('status')||id==='status') slot.append(make('span',page.title));
      else if(id==='tree') slot.append(make('span','Selected layout'),make('code',page.target));
      else if(id==='inspector') slot.append(make('span','Validated on save'));
      else if(id==='help') slot.append(make('span','Saved as draft; publication is separate.'));
    }
    const textual=['routine','prompt','layout'].includes(page.mode);
    let loaded=false,dirty=false,busy=false;
    const pending = on=>{busy=on;load.disabled=on;save.disabled=on||!loaded;editor.disabled=on||!loaded;};
    editor.addEventListener('input',()=>{dirty=true;status.textContent='Unsaved';});
    async function reload() {
      if(busy||(dirty&&!confirm('Discard unsaved changes?'))) return;
      pending(true);
      try {const value=await request(page);editor.value=textual?value:JSON.stringify(value,null,2);loaded=true;dirty=false;status.textContent='Loaded';}
      catch(e){status.textContent=e.message;} finally{pending(false);}
    }
    load.addEventListener('click',reload);
    save.addEventListener('click',async()=>{
      if(busy||!loaded)return;pending(true);
      try{await request(page,textual?editor.value:JSON.parse(editor.value),true);dirty=false;status.textContent='Saved';}
      catch(e){status.textContent=e.message;}finally{pending(false);}
    });
    states.set(page.id,{root});host.replaceChildren(root);reload();
  }
  for(const [id,button] of tabs) button.setAttribute('aria-current',id===page.id?'page':'false');
}
if(pages.length)open(pages[0]);
