// Reusable JSON definition editor; all authority and persistence remain in CS.
export function mountDefinitionEditor(host, options) {
  const make=(tag,text='')=>{const el=document.createElement(tag);el.textContent=text;return el;};
  const fixed=options.fixed??null, dynamic=typeof options.list==='function';
  const controls=make('div'), status=make('p'), editor=make('textarea'), result=make('div');
  const load=make('button','Load'), save=make('button','Save'), remove=make('button','Delete');
  const discover=make('button','Discover tools'), pick=make('select'), name=make('input');
  status.setAttribute('role','status');editor.rows=12;editor.spellcheck=false;
  editor.setAttribute('aria-label',options.title+' JSON');
  pick.setAttribute('aria-label',options.title+' definitions');
  name.setAttribute('aria-label','Definition name');name.maxLength=64;
  name.placeholder='Definition name';
  let names=[], current=null, loaded=false, dirty=false, busy=false;
  if(dynamic){
    const labels=make('div'), listLabel=make('label','Existing definitions'), nameLabel=make('label','Name');
    listLabel.append(pick);nameLabel.append(name);labels.append(listLabel,nameLabel);host.append(labels);
  }
  controls.append(load,save);
  if(options.remove)controls.append(remove);
  if(options.discover)controls.append(discover);
  controls.append(status);host.append(editor,controls,result);
  function state(){
    const same=!dynamic||name.value===current;
    load.disabled=busy;save.disabled=busy||!loaded||!same;
    remove.disabled=busy||!loaded||!same||!names.includes(current);
    discover.disabled=busy||!loaded||dirty||!same||(dynamic&&!names.includes(current));
    editor.disabled=busy||!loaded;pick.disabled=busy;name.disabled=busy;
  }
  async function run(fn){
    if(busy)return;busy=true;state();
    try{await fn();}catch(error){status.textContent=error.message;}finally{busy=false;state();}
  }
  function clean(){return !dirty||confirm('Discard unsaved changes?');}
  async function inventory(){
    if(!dynamic)return;
    names=await options.list();
    pick.replaceChildren(new Option('New definition',''),...names.map(item=>new Option(item,item)));
    pick.value=names.includes(current)?current:'';
  }
  function parse(){
    const value=JSON.parse(editor.value);
    if(!value||Array.isArray(value)||typeof value!=='object')throw Error('JSON object required');
    return value;
  }
  function checkedName(){
    const value=dynamic?name.value.trim():fixed;
    if(dynamic&&!/^[A-Za-z0-9_-]{1,64}$/.test(value))throw Error('Invalid definition name');
    return value;
  }
  async function open(){
    const id=checkedName(), value=await options.read(id);
    current=id;if(dynamic){name.value=id;pick.value=names.includes(id)?id:'';}
    editor.value=JSON.stringify(value,null,2);loaded=true;dirty=false;result.replaceChildren();
    status.textContent=dynamic&&!names.includes(id)?'New draft':'Loaded';
  }
  editor.oninput=()=>{dirty=true;status.textContent='Unsaved';state();};
  name.oninput=state;
  pick.onchange=()=>{
    if(!clean()){pick.value=names.includes(current)?current:'';return;}
    name.value=pick.value;
    if(!pick.value){current=null;loaded=false;dirty=false;editor.value='';result.replaceChildren();state();return;}
    run(open);
  };
  load.onclick=()=>{if(clean())run(open);};
  save.onclick=()=>run(async()=>{
    await options.save(current,parse());dirty=false;await inventory();
    result.replaceChildren();status.textContent='Saved; no execution grant';
  });
  remove.onclick=()=>{if(confirm('Delete this owned definition?'))run(async()=>{
    await options.remove(current);current=null;loaded=false;dirty=false;editor.value='';name.value='';
    result.replaceChildren();await inventory();status.textContent='Deleted';
  });};
  discover.onclick=()=>run(async()=>{
    const found=await options.discover(current);
    result.replaceChildren();
    const missing=make('p',found.missing?.length?'Missing selected tools: '+found.missing.join(', '):'');
    if(missing.textContent)result.append(missing);
    const list=make('div'), checks=[];
    for(const row of found.tools??[]){
      const label=make('label'), box=make('input'), details=make('details'), summary=make('summary','Schema');
      box.type='checkbox';box.checked=found.selected?.includes(row.name)??false;
      label.append(box,document.createTextNode(row.name));details.append(summary,make('pre',JSON.stringify(row,null,2)));
      const entry=make('div');entry.append(label,details);list.append(entry);checks.push([row.name,box]);
    }
    const apply=make('button','Use selected names in draft');
    apply.onclick=()=>{
      if(busy||!loaded)return;
      try{const value=parse();value.tools=checks.filter(([,box])=>box.checked).map(([id])=>id);
        editor.value=JSON.stringify(value,null,2);dirty=true;status.textContent='Unsaved selection';state();
      }catch(error){status.textContent=error.message;}
    };
    result.append(list,apply);status.textContent='Discovered; save explicit selection to keep it';
  });
  state();run(async()=>{if(dynamic){await inventory();status.textContent='Choose or name a definition, then Load';}
                         else await open();});
}
