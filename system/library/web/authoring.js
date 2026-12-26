import { mountPanelLayout, normalizePanelLayout } from '/lib/webengine/core/panel-layout.js';
import pages from '/authoring-data.js';
import { mountDefinitionEditor, commandArguments } from '/lib/webengine/definition-editor.js';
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
    const options={title:page.title,fixed:page.target,read:()=>request(page),
                   save:(_name,value)=>request(page,value,true)};
    if(['chat','role','alias'].includes(page.mode)){
      const item=name=>'/item-'+Array.from(name,c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join('');
      delete options.fixed;
      options.list=()=>request(page,undefined,false,'/list');
      options.read=name=>request(page,undefined,false,item(name));
      options.save=(name,value)=>request(page,value,true,item(name));
      options.hierarchy=page.mode==='role';
      options.validateName=name=>page.mode==='alias'?false:page.mode==='role'?/^[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)*$/.test(name)&&!/^system(?::|$)/i.test(name):/^[A-Za-z0-9_-]{1,64}$/.test(name);
    }else if(['routine','prompt','layout'].includes(page.mode)){
      options.format=value=>value;options.parse=text=>text;
    }else if(page.mode==='memory'){
      options.parse=text=>JSON.parse(text);
    }else if(page.mode==='mcp'){
      options.discover=()=>request(page,{},true,'/discover');
    }else if(page.mode==='tool'){
      options.mapping=commandArguments;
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
