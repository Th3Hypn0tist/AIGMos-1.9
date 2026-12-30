// Shared definition editor. Transport selects a resource; CS owns validation and persistence.
import { createWebGUI } from '/lib/webgui/webgui.js';
import { capture } from '/lib/webengine/diagnostics.js';
const make = (tag, text='') => { const el=document.createElement(tag); el.textContent=text; return el; };
const control = (tag, text='') => {
  const el=make(tag,text);
  el.className=tag==='button'?'wg-button':tag==='select'?'wg-select':'wg-input';
  return el;
};
const field = (label, el) => {
  const node=make('label',label);node.className='wg-field';node.append(el);return node;
};
const object = value => value && typeof value==='object' && !Array.isArray(value);

// One reusable confirmation popup for exact definition deletion.
export function bindDefinitionRemoval(trigger, host, {describe, remove, onError}) {
  const gui=createWebGUI({document,theme:null});
  let message, confirmButton, target, busy=false;
  const popup=gui.bindPopup(trigger,{host,title:'Delete definition',onError,
    onOpen:()=>{target=describe();message.textContent=target.message;confirmButton.disabled=busy||!target.name;},
    mount:content=>{
      message=make('p');confirmButton=control('button','Delete');
      content.append(message,confirmButton);
      confirmButton.onclick=async()=>{
        if(busy||!target?.name)return;
        busy=true;confirmButton.disabled=true;
        try{await remove(target.name);gui.hide(popup.dialog);}
        catch(error){onError?.(error);message.textContent=error.message;}
        finally{busy=false;confirmButton.disabled=false;}
      };
    }});
  return popup;
}

// Generic ordered list of one-key bindings; no new CS syntax or execution.
// This selection describes the existing Tool V1 descriptor, not a new schema.
export const commandArguments = Object.freeze({
  owner:['handler'], list:'arguments', head:'ref',
  kinds:['literal','json'], labels:{literal:'Literal CS argument',json:'JSON input',project_relative:'Project-relative input'},
  max:16
});

function mountBindings(host, spec, read, write) {
  const bar=make('div'), head=control(spec.choices?'select':'input'), count=control('input'), rows=make('div'), preview=make('pre');
  bar.className='wg-definition-heading';count.type='number';count.min=0;count.max=spec.max;count.step=1;
  rows.className='wg-definition-bindings';preview.setAttribute('aria-label','Command preview');
  bar.append(field('CS command',head),field('Argument count',count));
  host.append(bar,rows,field('Preview',preview));
  let value=null, owner=null, disabled=true, choices=null;head.disabled=count.disabled=true;host.hidden=true;
  const show=()=>{preview.textContent=owner
    ? [owner[spec.head],...owner[spec.list].map(row=>object(row)&&Object.keys(row).length===1
      ? ('literal' in row?row.literal:'<'+Object.values(row)[0]+'>'):'<?>')].join(' ') : '';};
  function render(){
    rows.replaceChildren();
    if(!owner)return;
    owner[spec.list].forEach((row,index)=>{
      const line=make('div'), input=control('input'), binding=control('select');
      line.className='wg-definition-heading';
      const keys=object(row)?Object.keys(row):[], kind=keys.length===1?keys[0]:'';
      const supported=spec.kinds.includes(kind), known=Object.hasOwn(spec.labels,kind);
      if(!supported)binding.append(new Option(known?spec.labels[kind]:'Unrecognized mapping',kind));
      for(const type of spec.kinds)binding.append(new Option(spec.labels[type],type));
      binding.value=kind;input.value=keys.length===1&&typeof row[kind]==='string'?row[kind]:'';
      input.disabled=disabled||!supported;binding.disabled=disabled||!supported;
      input.oninput=()=>{owner[spec.list][index]={[binding.value]:input.value};write(value);show();};
      binding.onchange=()=>{owner[spec.list][index]={[binding.value]:input.value};write(value);show();};
      line.append(field('Argument '+(index+1),input),field('Binding',binding));rows.append(line);
    });
  }
  function renderHead(){
    const current=owner?.[spec.head]??'';
    if(spec.choices){
      const available=choices??[];
      head.replaceChildren(...available.map(choice=>new Option(choice,choice)));
      if(!available.includes(current))head.append(new Option(current+' (unavailable)',current));
    }
    head.value=current;
    head.disabled=disabled||Boolean(spec.choices&&!choices);
  }
  if(spec.choices)Promise.resolve().then(()=>spec.choices()).then(rows=>{
    if(!Array.isArray(rows)||rows.some(row=>typeof row!=='string'))throw Error('Invalid command inventory');
    choices=rows;renderHead();
  }).catch(()=>{choices=[];renderHead();});
  function load(){
    try{
      value=read();owner=spec.owner.reduce((node,key)=>object(node)?node[key]:null,value);
      if(!object(owner)||typeof owner[spec.head]!=='string'||!Array.isArray(owner[spec.list])
          ||owner[spec.list].length>spec.max)owner=null;
    }catch{owner=null;}
    host.hidden=!owner;
    if(!owner){rows.replaceChildren();return;}
    renderHead();count.value=owner[spec.list].length;render();show();
  }
  head.oninput=()=>{if(!owner||disabled)return;owner[spec.head]=head.value;write(value);show();};
  count.onchange=()=>{
    if(!owner||disabled)return;
    const n=count.valueAsNumber, data=owner[spec.list];
    if(!Number.isInteger(n)||n<0||n>spec.max){count.value=data.length;return;}
    if(n<data.length&&!confirm('Remove trailing arguments?')){count.value=data.length;return;}
    while(data.length<n)data.push({[spec.kinds[0]]:''});
    data.length=n;write(value);render();show();
  };
  return {load,disable(on){if(disabled===on)return;disabled=on;count.disabled=on;renderHead();render();}};
}

function routineCall(line, documentValue){
  if(!documentValue||!Object.hasOwn(documentValue.calls,line))return null;
  const call=documentValue.calls[line];
  const details=make('details');details.className='wg-flow-call';
  details.append(make('summary',call.target));
  if(call.status){details.append(make('p',call.status));return details;}
  details.addEventListener('toggle',()=>{
    if(!details.open||details.childElementCount>1)return;
    const children=make('div');children.className='wg-flow-children';
    for(const command of call.document.lines){
      const node=make('div');node.className='wg-flow-node';node.append(make('code',command));
      const nested=routineCall(command,call.document);if(nested)node.append(nested);
      children.append(node);
    }
    details.append(children);
  });
  return details;
}

export function mountDefinitionEditor(host, options) {
  const operations=options.operations;
  const fixed=options.fixed??null, dynamic=typeof operations.list==='function', tracked=typeof operations.receipt==='function';
  const controls=make('div'), status=make('p'), editor=control('textarea'), result=make('div');
  const load=control('button',options.viewer?'View':'Edit'), save=control('button','Save'), remove=control('button','Delete');
  const find=control('button',options.viewer?'Find':'Find / Replace'), refresh=control('button','Refresh');
  const discover=control('button','Discover tools'), name=control('input');
  const chooseModel=control('button','Choose installed model');
  host.classList.add('wg-editor-panel');controls.className='wg-definition-controls';
  status.setAttribute('role','status');editor.rows=12;editor.spellcheck=false;
  editor.setAttribute('aria-label',options.title+' source');
  name.setAttribute('aria-label','Definition name');name.maxLength=options.maxName??64;
  name.placeholder=options.placeholder??'Definition name';
  let entries=new Map(), current=null, loaded=false, dirty=false, busy=false, original=null;
  let originalPresent=false, awaiting=false;
  let routineSource=null, scopeRows=[], selectedScope='';
  const scope=options.entityScopes?control('select'):null;
  if(scope){scope.setAttribute('aria-label','Routine entity');host.append(field('Entity',scope));}
  const scoped=()=>scope?.value??'';
  // One longest-prefix entity selection; library and active namespaces can overlap by prefix.
  const scopeOwns=value=>!!scoped()&&[...scope.options].map(row=>row.value)
    .filter(prefix=>prefix&&value.startsWith(prefix)).sort((a,b)=>b.length-a.length)[0]===scoped();
  const readOnly=()=>entries.get(current)?.read_only===true||options.readOnly===true||scoped()==='#R:system:';
  const exists=()=>entries.has(current);
  const format=options.format??(value=>JSON.stringify(value,null,2));
  let array=null;
  function parse(){
    if(array)return options.arrayJSON?array.value().map(item=>JSON.parse(item)):options.arrayText?array.value():array.value().join('\n');
    if(options.parse)return options.parse(editor.value);
    const value=JSON.parse(editor.value);
    if(!object(value))throw Error('JSON object required');
    return value;
  }
  const navigation=dynamic?createWebGUI({document,theme:null}).collectionNavigator({
    title:options.title,search:operations.searchItems,
    onSelect:id=>{if(clean()){name.value=id;run(open);}},
    onNew:options.readOnly?null:()=>{if(clean())reset();},
    onFolder:()=>{if(!clean())return false;reset();return true;}
  }):null;
  const body=navigation?navigation.content:host;
  if(navigation){host.append(navigation.root);if(!options.viewer)body.append(field('Name',name));}
  const bindingHost=make('div');
  if(options.mapping)body.append(bindingHost);
  const bindings=options.mapping?mountBindings(bindingHost,options.mapping,parse,value=>{
    editor.value=format(value);dirty=true;status.textContent='Unsaved';state();
  }):null;
  const details=bindings?make('details'):null;
  if(options.array){
    array=createWebGUI({document,theme:null}).arrayEditor({empty:()=>options.arrayJSON?'null':'',
      renderExtra:options.routine?line=>routineCall(line,routineSource):null,
      onChange:()=>{dirty=true;status.textContent='Unsaved';state();}});
    if(options.routine)array.root.classList.add('wg-array-flow');
    body.append(array.root);
  }else if(details){details.append(make('summary','Definition JSON'),editor);body.append(details);}
  else body.append(editor);
  controls.append(load,find);if(options.refreshMs)controls.append(refresh);if(!options.readOnly)controls.append(save);
  if(operations.delete)controls.append(remove);
  if(options.discover)controls.append(discover);
  if(options.modelChoices)controls.append(chooseModel);
  const actions=(options.actions??[]).map(action=>[action,control('button',action.label)]);
  for(const [,button] of actions)controls.append(button);
  body.append(controls,status,result);
  const writable=()=>loaded&&!busy&&!awaiting&&!readOnly()&&(!dynamic||name.value===current);
  createWebGUI({document,theme:null}).findReplace(find,{
    host:body,search:operations.search,replace:operations.replace,
    read:()=>array?array.value():[editor.value],writable,
    write:parts=>{
      if(!writable())throw Error('Selected draft is not writable');
      if(array)array.set(parts);else editor.value=parts[0];
      dirty=true;status.textContent='Unsaved';bindings?.load();state();
    },
    onError:error=>{capture(error,'Definition editor');status.textContent=error.message;}
  });
  function state(){
    const same=!dynamic||name.value===current, mutable=loaded&&same&&!readOnly()&&!awaiting;
    load.disabled=busy||!!scope&&!scoped();save.disabled=busy||!mutable;
    refresh.disabled=busy;find.disabled=busy||!loaded||!!awaiting;
    if(scope)scope.disabled=busy;
    remove.disabled=busy||!mutable||!exists();
    discover.disabled=busy||!loaded||dirty||!same||(dynamic&&!exists());
    chooseModel.disabled=busy||!mutable||!exists();
    array?.setState(busy||!loaded||!!awaiting,readOnly());
    editor.disabled=busy||!loaded||!!awaiting;editor.readOnly=readOnly();navigation?.setDisabled(busy);name.disabled=busy;
    bindings?.disable(busy||!mutable);
    for(const [action,button] of actions)button.disabled=busy||
      (!action.global&&(!loaded||!same||dirty||!exists()||(action.enabled&&!action.enabled(entries.get(current)))));
  }
  async function run(fn){
    if(busy)return;busy=true;state();
    try{await fn();}catch(error){capture(error,'Definition editor');status.textContent=error.message;}finally{busy=false;state();}
  }
  function clean(){return !dirty&&!awaiting||confirm(awaiting?'Leave this admitted job? It may still execute.':'Discard unsaved changes?');}
  async function inventory(){
    if(!dynamic)return;
    let rows=await operations.list();
    if(scope){
      const previous=scoped();scopeRows=rows.items;
      scope.replaceChildren(new Option('Select entity',''),...rows.entities.map(row=>new Option(row.name,row.prefix)));
      if(rows.entities.some(row=>row.prefix===previous))scope.value=previous;
      selectedScope=scoped();
      rows=scopeRows.filter(row=>scopeOwns(row.name));
    }
    showRows(rows);
  }
  function showRows(rows){
    entries=new Map(rows.map(row=>typeof row==='string'?[row,{name:row}]:[row.name,row]));
    navigation.setItems([...entries].map(([id,row])=>{
      const path=options.hierarchy&&!id.startsWith('&')&&!id.startsWith('$')?id.split(':'):[id];
      return {id,path,label:path[path.length-1]+(row.read_only?' (read only)':'')+(row.selected?' (bound)':'')};
    }));
    navigation.select(entries.has(current)?current:null);
  }
  function checkedName(){
    const raw=dynamic?name.value.trim():fixed;
    const value=dynamic&&options.normalizeName?options.normalizeName(raw):raw;
    if(scope&&(!scopeOwns(value)||(!entries.has(value)&&(scoped()==='#R:system:'||value===scoped()))))
      throw Error('Select a routine in the chosen entity');
    if(dynamic&&!entries.has(value)&&!(options.validateName??(id=>/^[A-Za-z0-9_-]{1,64}$/.test(id)))(value))
      throw Error(options.invalidName??'Invalid definition name');
    return value;
  }
  async function open(){
    const id=checkedName(),value=await operations.edit(id,entries.get(id));
    current=id;if(dynamic){name.value=id;navigation.select(exists()?id:null);}
    originalPresent=dynamic?entries.has(id):true;
    original=originalPresent?value:null;awaiting=false;
    if(options.routine){
      if(!Array.isArray(value.lines)||!object(value.calls))throw Error('Routine document required');
      routineSource=value;array.set(value.lines);
    }else if(array&&options.arrayJSON){
      if(!Array.isArray(value))throw Error('Ordered array required');
      array.set(value.map(item=>JSON.stringify(item)));
    }else if(array){
      if(options.arrayText&&(!Array.isArray(value)||value.some(line=>typeof line!=='string')))throw Error('Ordered CS command array required');
      if(!Array.isArray(value)&&typeof value!=='string')throw Error('Ordered array required');
      array.set(Array.isArray(value)?value:value?value.replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n'):[]);
    }
    else editor.value=format(value);loaded=true;dirty=false;result.replaceChildren();
    bindings?.load();if(details)details.open=bindingHost.hidden;
    status.textContent=readOnly()?'Read only':dynamic&&!exists()?'New draft':'Loaded';
  }
  function reset(){
    current=null;loaded=false;dirty=false;original=null;originalPresent=false;awaiting=false;routineSource=null;editor.value='';array?.set([]);name.value=scope?scoped():typeof options.newName==='function'?options.newName():options.newName??'';
    navigation?.select(null);result.replaceChildren();bindings?.load();status.textContent='Name a definition, then Edit';state();
  }
  if(scope){
    scope.onchange=()=>{
      if(!clean()){scope.value=selectedScope;return;}
      selectedScope=scoped();showRows(scopeRows.filter(row=>scopeOwns(row.name)));reset();
    };
  }
  editor.oninput=()=>{dirty=true;status.textContent='Unsaved';bindings?.load();state();};
  name.oninput=state;
  async function refreshCommitted(){
    const selected=current;
    await inventory();
    if(selected&&entries.has(selected)){name.value=selected;await open();}
    else if(selected){reset();status.textContent='Entry not present in current STATE';}
  }
  refresh.onclick=()=>{if(clean())run(refreshCommitted);};
  load.onclick=()=>{if(clean())run(async()=>{if(tracked)await inventory();await open();});};
  save.onclick=()=>run(async()=>{
    const value=parse(), receipt=await operations.save(current,value,original,originalPresent);
    if(tracked){
      awaiting={id:receipt.id,operation:'Save'};dirty=true;
      status.textContent=receipt.accepted?'Save admitted; waiting for TER':'Save admission unknown; checking TER';return;
    }
    original=value;originalPresent=true;dirty=false;await inventory();
    if(options.routine)await open();
    result.replaceChildren();status.textContent='Saved';
  });
  if(operations.delete)bindDefinitionRemoval(remove,body,{
    describe:()=>({name:current,message:options.deleteMessage?.(current)??('Delete '+current+'?')}),
    remove:async selected=>{
      if(busy||awaiting||selected!==current||!originalPresent||!exists()||readOnly())throw Error('Refresh the selected definition');
      busy=true;state();
      try{
        const receipt=await operations.delete(selected,original,originalPresent);
        if(tracked){
          awaiting={id:receipt.id,operation:'Delete'};
          status.textContent=receipt.accepted?'Delete admitted; waiting for TER':'Delete admission unknown; checking TER';return;
        }
        reset();await inventory();status.textContent='Deleted';
      }finally{busy=false;state();}
    },onError:error=>{capture(error,'Definition editor');status.textContent=error.message;}
  });
  discover.onclick=()=>run(async()=>{
    const found=await options.discover(current);result.replaceChildren();
    if(found.missing?.length)result.append(make('p','Missing selected tools: '+found.missing.join(', ')));
    const list=make('div'),checks=[];
    for(const row of found.tools??[]){
      const label=make('label'), box=make('input'), details=make('details'), summary=make('summary','Schema');
      box.type='checkbox';box.checked=found.selected?.includes(row.name)??false;
      label.append(box,document.createTextNode(row.name));details.append(summary,make('pre',JSON.stringify(row,null,2)));
      const entry=make('div');entry.append(label,details);list.append(entry);checks.push([row.name,box]);
    }
    const apply=control('button','Use selected names in draft');
    apply.onclick=()=>{
      if(busy||!loaded||readOnly())return;
      try{const value=parse();value.tools=checks.filter(([,box])=>box.checked).map(([id])=>id);
        editor.value=format(value);dirty=true;status.textContent='Unsaved selection';state();
      }catch(error){capture(error,'Definition editor');status.textContent=error.message;}
    };
    result.append(list,apply);status.textContent='Discovered; save explicit selection to keep it';
  });
  chooseModel.onclick=()=>run(async()=>{
    const draft=parse(), rows=await options.modelChoices(current,draft);
    result.replaceChildren();
    const select=control('select'), apply=control('button','Use selected model');
    select.setAttribute('aria-label','Installed models');
    rows.forEach((row,i)=>select.append(new Option(row.model,String(i))));
    apply.disabled=!rows.length;
    apply.onclick=()=>{
      if(busy||readOnly())return;
      try{
        const row=rows[Number(select.value)], value=parse();
        if(!row)return;
        editor.value=format({...value,provider:row.provider,model:row.model,digest:row.digest});
        dirty=true;status.textContent='Unsaved model selection';state();
      }catch(error){capture(error,'Definition editor');status.textContent=error.message;}
    };
    result.append(select,apply);status.textContent=rows.length?'Choose installed model':'No installed models';
  });
  for(const [action,button] of actions)button.onclick=()=>run(async()=>{
    await action.run(current);await inventory();status.textContent=action.done??'Updated';
  });
  state();run(async()=>{
    if(dynamic){await inventory();const initial=options.initial?.();
      if(initial&&entries.has(initial)){name.value=initial;await open();}else reset();}
    else await open();
  });
  async function pollReceipt(){
    const job=awaiting;
    const receipt=await operations.receipt(job.id);
    if(!receipt){status.textContent=job.operation+' receipt unavailable; do not retry automatically';return;}
    if(receipt.status==='pending'){status.textContent=job.operation+' admitted; waiting for TER';return;}
    if(!['ok','error','cancelled'].includes(receipt.status))throw Error('Invalid TER completion');
    awaiting=false;
    if(receipt.status!=='ok'){
      dirty=true;
      status.textContent=job.operation+' '+receipt.status+(receipt.code?': '+receipt.code:'');
      return;
    }
    dirty=false;
    if(job.operation==='Delete'){reset();await inventory();status.textContent='Deleted';}
    else {await refreshCommitted();status.textContent='Saved (TER completed)';}
  }
  if(options.refreshMs)setInterval(()=>{
    if(!host.isConnected||busy)return;
    if(awaiting){run(pollReceipt);return;}
    // Do not change the snapshot or replace an unsaved/new draft.
    if(dirty||current&&(!originalPresent||name.value!==current))return;
    run(refreshCommitted);
  },options.refreshMs);
  return {
    changeCollection(update){if(busy||!clean())return;return run(async()=>{await update();await inventory();reset();});},
    insertText(text){
      if(array||!options.parse||!writable()){
        status.textContent='Open a writable draft first';return;
      }
      if(typeof text!=='string'||!text)return;
      // Edit the draft only; normal Save and binding remain explicit.
      const currentText=editor.value.trimEnd();
      if(currentText.split(/\s+/).includes(text))return;
      editor.value=currentText+(currentText?'\n':'')+text+'\n';
      dirty=true;status.textContent='Unsaved';bindings?.load();state();editor.focus();
    }
  };
}
