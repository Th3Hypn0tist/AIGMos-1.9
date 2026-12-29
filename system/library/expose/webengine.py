# deps: []
# libs: ["ERROR", "PUBLIC_HTTP", "WEB_PUBLIC_ASSETS"]
# target: CP
"""Explicit WebEngine public transport (UNLOCKED).

HC.EXPOSE owns lifecycle. HTTP serves only preselected public assets and
optionally a detached published SITE snapshot; no request-time CS, DWH/STATE,
Python execution, credential handling or filesystem routing. Protected panel
actions must use a separate selected authenticated ingress.
"""
import ipaddress
import json
import os
from http.server import BaseHTTPRequestHandler
from system.lib.public_http_cp import PublicHTTPBinding, PublicHTTPServer
from pathlib import Path
from system.lib.web_public_assets import validate_public_assets, MAX_ASSET_BYTES

DEFAULT_PORT = 80
_HTML = "text/html; charset=utf-8"
_JS = "text/javascript; charset=utf-8"
_CSS = "text/css; charset=utf-8"

# Explicit public library surface, independent of source checkout contents.
# No tests, contracts, configuration, backups, user files or symlink traversal
# by an HTTP request. This snapshot follows WebLayoutMONO's public URLs.
_ENGINE = (
    "webengine.js", "core/access.js", "core/actions.js",
    "core/composition.js", "core/content.js", "core/dwh.js",
    "core/identity.js", "core/instance-root.js",
    "core/metamodule-catalog.js", "core/panel-layout.js",
    "core/projector-id.js", "core/projector-resolver.js",
    "core/renderer.js", "core/site-tree-projections.js", "core/site-tree.js",
)
_GUI = ("webgui.js", "core/dom-structure.js", "core/theme.js")
_STYLE = ("style.css", "webengine.css", "webgui.css", "themes/dark.css",
          "themes/light.css", "tokens/base.css")
_INDEX = b"""<!doctype html>
<html lang="en" data-theme="dark"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AIGMos WebEngine</title><link rel="stylesheet" href="/style/style.css">
<script type="module" src="/lib/webengine/diagnostics.js"></script>
<script type="module" src="/lib/webengine/front.js"></script>
</head><body class="we-shell"><main class="we-main"><div class="we-page">
<h1>AIGMos WebEngine</h1><p id="engine-status" role="status">Loading WebEngine...</p>
<p>No public MetaModule page selected for this instance.</p>
</div></main></body></html>"""
_FRONT = b"""import { WEBENGINE_VERSION } from './webengine.js';
document.getElementById('engine-status').textContent =
  'WebEngine ' + WEBENGINE_VERSION + ' | public transport active';
"""



def public_assets(source_root, selected_pages=None, site=None, *, projectors=None, package_style=None, diagnostics=False):
    """Compose the public library and explicitly selected MetaModule assets.

    selected_pages and site are trusted build/host input, not a dynamic
    directory, client parameter or permission grant. Protected projections
    are not public assets.
    Multiple page URLs may coexist; the host selects any root page explicitly.
    """
    base = Path(source_root) / "system/library/WebLayoutMONO"
    assets = {"/": (_HTML, _INDEX), "/lib/webengine/front.js": (_JS, _FRONT)}
    for directory, prefix, names, mime in (
        ("WebEngine", "/lib/webengine/", _ENGINE, _JS),
        ("WebGUI", "/lib/webgui/", _GUI, _JS),
        ("WebGUI", "/lib/webgui/", ("themes/default.css",), _CSS),
        ("Style", "/style/", _STYLE, _CSS),
    ):
        for name in names:
            with (base / directory / name).open("rb") as stream:
                assets[prefix + name] = (mime, stream.read(MAX_ASSET_BYTES + 1))
    with (Path(source_root) / "system/library/web/definition_editor.js").open("rb") as stream:
        assets["/lib/webengine/definition-editor.js"] = (_JS, stream.read(MAX_ASSET_BYTES + 1))
    with (Path(source_root) / "system/library/web/diagnostics.js").open("rb") as stream:
        assets["/lib/webengine/diagnostics.js"] = (_JS, stream.read(MAX_ASSET_BYTES + 1))
    if selected_pages is not None:
        for path, row in validate_public_assets(selected_pages).items():
            if path != "/" and (path in assets or path.startswith(("/lib/", "/style/"))):
                raise ValueError("Reserved WebEngine public route")
            assets[path] = row
    if site is not None:
        for path, row in site_assets(site, projectors=projectors, package_style=package_style, diagnostics=diagnostics).items():
            if path != "/" and path in assets:
                raise ValueError("Conflicting selected SITE route")
            assets[path] = row
    return validate_public_assets(assets)


# The shell and renderer are generic. Each logical page receives the same
# static shell; published #SITE decides which logical URLs actually exist.
_SITE_INDEX = b"""<!doctype html>
<html lang="en" data-theme="dark"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AIGMos WebEngine</title><link rel="stylesheet" href="/style/style.css">
<script type="module" src="/lib/webengine/diagnostics.js"></script>
<script type="module" src="/lib/webengine/site-front.js"></script>
</head><body><main id="site" role="status">Loading SITE...</main></body></html>"""
_SITE_FRONT = b"""import { createSiteTreeIndex, resolveSiteNodeByPath } from './core/site-tree.js';
import { createWebEngineShell } from './core/composition.js';
import { mountPanelLayout, normalizePanelLayout } from './core/panel-layout.js';
import snapshot from './site-data.js';
import { mountSiteProjector } from './site-projectors.js';
import { capture } from './diagnostics.js';

const host = document.getElementById('site');
try {
  const tree = createSiteTreeIndex(snapshot.tree);
  const path = location.pathname;
  const node = resolveSiteNodeByPath(tree, path);
  if (!node || !Object.hasOwn(snapshot.layouts, path)) throw new Error('Missing page');
  function resolveProjector(page,panel){
    if(panel!==null)return snapshot.projectors?.[page]?.[panel];
    if(!Object.hasOwn(snapshot.layouts,page))return null;
    return {kind:'popup_page',mount:host=>mountPage(host,page,false)};
  }
  function mountPage(host,page,top){
    const layout=snapshot.layouts[page],placements=[];
    function visit(item){
      if(item.type==='panel')placements.push({id:item.id});
      else for(const child of item.children??item.cells??[])visit(child);
    }
    visit(layout);
    const slots=mountPanelLayout(document,host,normalizePanelLayout(layout,placements));
    for(const [id,slot] of slots){
      if(top)slot.id='site-panel-'+id;
      const projector=resolveProjector(page,id);
      if(!projector||!mountSiteProjector(slot,projector,resolveProjector)){
        slot.textContent='Not available';slot.dataset.state='unbound';slot.classList.add('we-layout-unbound');
      }
    }
  }
  const composition = createWebEngineShell({ document, siteTree: tree,
    currentPath: path });
  composition.root.classList.add('we-site-preview');
  composition.globalNavigation.remove();
  composition.header.append(composition.breadcrumbs);
  for(const item of composition.breadcrumbs.querySelectorAll('[aria-current="page"]')){
    const label=document.createElement('span');label.className='we-nav-item';label.textContent=item.textContent;label.setAttribute('aria-current','page');item.replaceWith(label);
  }
  if(composition.pageContext.localNavigation.length){
    const menu=document.createElement('details'), label=document.createElement('summary');
    menu.className='we-site-menu';label.textContent='Pages';menu.append(label,composition.localNavigation);
    composition.header.append(menu);
  }else{composition.localNavigation.remove();}

  const selectedChat=new URLSearchParams(location.hash.slice(1)).get('chat');
  if(selectedChat&&/^[A-Za-z0-9_-]{1,64}$/.test(selectedChat)){
    for(const link of composition.header.querySelectorAll('a[href]')){
      const url=new URL(link.href,location.href);
      if(url.origin===location.origin){url.hash='chat='+encodeURIComponent(selectedChat);link.href=url.href;}
    }
  }
  mountPage(composition.page,path,true);
  document.title = node.label;
  host.replaceWith(composition.root);
} catch (error) {
  capture(error, 'SITE bootstrap');
  host.textContent = 'Published SITE unavailable';
}
"""


_SITE_PROJECTORS = br"""import { mountDefinitionEditor, commandArguments, bindDefinitionRemoval } from './definition-editor.js';
import { createWebGUI } from '/lib/webgui/webgui.js';
import { capture, requestJSON } from './diagnostics.js';

const definitionItem=name=>'item-'+Array.from(name,c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join('');

function mountScopedEditor(slot,request,mode,commandChoices=false){
  const title=mode==='tool'?'Tool Editor':'MCP Editor';
  const options={title,operations:{
    list:()=>request('list'),edit:name=>request(definitionItem(name)),
    save:(name,definition)=>request('save',{name,value:definition}),
    delete:name=>request('delete',{name})}};
  if(mode==='mcp')options.discover=name=>request('mcp_discover',name);
  else {
    options.mapping=commandChoices?{...commandArguments,choices:()=>request('tool_commands')}:commandArguments;
    options.hierarchy=true;options.maxName=256;
    options.validateName=name=>name.length<=256&&name.split(':').every(part=>/^[A-Za-z0-9_-]{1,64}$/.test(part));
  }
  mountDefinitionEditor(slot,options);
}

function mountProviderEditor(slot,request,before=null){
    const box=document.createElement('details'), summary=document.createElement('summary');
    const aliases=document.createElement('select'), name=document.createElement('input'), port=document.createElement('input');
    const prepare=document.createElement('button'), command=document.createElement('textarea'), note=document.createElement('p');
    const aliasLabel=document.createElement('label'), nameLabel=document.createElement('label'), portLabel=document.createElement('label');
    summary.textContent='Provider aliases'; aliasLabel.textContent='Configured aliases'; aliasLabel.append(aliases);
    nameLabel.textContent='Alias'; nameLabel.append(name); name.maxLength=64;
    portLabel.textContent='Ollama loopback port'; portLabel.append(port); port.type='number';port.min=1;port.max=65535;
    prepare.textContent='Prepare owner command'; command.readOnly=true; command.rows=2;
    command.setAttribute('aria-label','Offline provider owner command'); note.setAttribute('role','status');
    box.append(summary,aliasLabel,nameLabel,portLabel,prepare,command,note);slot.insertBefore(box,before);
    let rows=[];
    function fill(){
      const row=rows.find(item=>item.alias===aliases.value);
      name.value=row?row.alias:'';port.value=row?row.port:11434;command.value='';
    }
    box.ontoggle=async()=>{
      if(!box.open)return;
      try{
        rows=await request('providers');
        aliases.replaceChildren(new Option('New alias',''),...rows.map(row=>new Option(row.alias+' :'+row.port,row.alias)));
        fill();note.textContent='Endpoint edits are offline owner operations. Stop AIGMos before applying.';
      }catch(error){capture(error,'SITE projector');note.textContent=error.message;}
    };
    aliases.onchange=fill;
    prepare.onclick=()=>{
      const n=Number(port.value);
      if(!/^[A-Za-z0-9_][A-Za-z0-9_-]{0,63}$/.test(name.value)||!Number.isInteger(n)||n<1||n>65535){
        note.textContent='Invalid alias or port';return;
      }
      command.value='python3 AIGMos.py --q-provider '+name.value+' '+n;
    };
    return box;
  }

function mountQueueAliases(slot,request){
  const box=document.createElement('details'), summary=document.createElement('summary');
  summary.textContent='Model aliases';box.open=true;
  const pick=document.createElement('select'), name=document.createElement('input'),
    providers=document.createElement('select'), models=document.createElement('select'),
    context=document.createElement('input'), output=document.createElement('input'),
    prepare=document.createElement('button'), command=document.createElement('textarea'), status=document.createElement('p');
  const label=(title,control)=>{const field=document.createElement('label');field.textContent=title;field.append(control);return field;};
  name.maxLength=64;
  for(const [input,max] of [[context,16777216],[output,1048576]]){input.type='number';input.min=1;input.max=max;input.step=1;}
  command.readOnly=true;command.rows=3;status.setAttribute('role','status');
  prepare.textContent='Prepare owner command';
  box.append(summary,label('Configured model alias',pick),label('Alias',name),label('Provider',providers),
    label('Installed model',models),label('Context',context),label('Output limit',output),prepare,command,status);
  slot.append(box);
  let rows=[], generation=0, ready=false;
  async function inventory(wanted){
    const sequence=++generation;ready=false;prepare.disabled=true;models.disabled=true;command.value='';
    try{
      const names=await request('alias-models-'+providers.value);
      if(sequence!==generation)return;
      models.replaceChildren(...names.map(model=>new Option(model,model)));
      if(names.includes(wanted))models.value=wanted;
      ready=names.length>0;
      status.textContent=ready?'Stop AIGMos before applying the owner command. Chat history is not modified.':'No installed model';
    }catch(error){capture(error,'SITE projector');if(sequence===generation)status.textContent=error.message;}
    finally{if(sequence===generation){models.disabled=false;prepare.disabled=!ready;}}
  }
  async function fill(){
    const row=rows.find(item=>item.alias===pick.value);
    const base=row??rows.find(item=>item.alias==='default');
    if(!base)return;
    name.value=row?row.alias:'';providers.value=base.provider;context.value=base.num_ctx;output.value=base.max_tokens;
    await inventory(base.model);
  }
  pick.onchange=fill;providers.onchange=()=>inventory('');
  for(const control of [name,context,output,models])control.oninput=()=>{command.value='';};
  const quote=value=>"'"+String(value).replaceAll("'","'\\"+"'"+ "'")+"'";
  prepare.disabled=true;
  prepare.onclick=()=>{
    const ctx=context.valueAsNumber,max=output.valueAsNumber;
    if(!ready||!/^[A-Za-z0-9_][A-Za-z0-9_-]{0,63}$/.test(name.value)||['cancel','status'].includes(name.value)
        ||!models.value||!Number.isInteger(ctx)||!Number.isInteger(max)||ctx<1||ctx>16777216||max<1||max>1048576||max>ctx){
      status.textContent='Invalid alias or token budgets';return;
    }
    command.value='python3 AIGMos.py --q-alias '+quote(name.value)+' '+quote(models.value)+
      ' --q-provider-name '+quote(providers.value)+' --chat-context '+ctx+' --chat-max-tokens '+max;
  };
  (async()=>{try{
    rows=await request('queue_aliases');const endpoints=await request('providers');
    pick.replaceChildren(new Option('New alias',''),...rows.map(row=>new Option(row.alias,row.alias)));
    providers.replaceChildren(...endpoints.map(row=>new Option(row.alias,row.alias)));
    pick.value='default';await fill();
  }catch(error){capture(error,'SITE projector');status.textContent=error.message;}})();
}

function mountPromptEditor(slot,request){
  let active='',collection='',writeRoot=null,writableRoots=[];
  const gui=createWebGUI({document,theme:null}),scope=gui.h('input'),apply=gui.button('Use collection',{className:'wg-button'});
  scope.className='wg-input';scope.placeholder='#P:custom or $custom';scope.setAttribute('aria-label','Prompt collection');
  const row=gui.h('div');row.className='wg-definition-heading';row.append(scope,apply);
  const activeLabel=document.createElement('p');slot.append(row,activeLabel);
  const segment=part=>/^[A-Za-z0-9_-]{1,64}$/.test(part);
  const validLeaf=(root,name)=>{
    if(!name.startsWith(root+':'))return false;
    const leaf=name.slice(root.length+1),parts=leaf.split(':');
    return leaf.length<=256&&parts.every(segment)&&(root.startsWith('#')||parts.length===1);
  };
  async function change(operation,value){
    const result=await request(operation,value);
    document.dispatchEvent(new Event('aigmos-prompts-changed'));
    return result;
  }
  const editor=mountDefinitionEditor(slot,{
    title:'System prompts',format:value=>value,parse:text=>text,hierarchy:true,maxName:512,
    newName:()=>writeRoot?writeRoot+':':'',
    normalizeName:name=>writeRoot&&name&&!/^[#$]/.test(name)?writeRoot+':'+name:name,
    validateName:name=>writableRoots.some(root=>validLeaf(root,name))&&!/^#P:system(?::|$)/i.test(name)
      &&!(name.startsWith('$')&&['model','input'].includes(name.split(':').at(-1))),
    invalidName:'Use a text symbol in the selected writable collection (one name for a $ list).',
    initial:()=>active,operations:{
    list:async()=>{const data=await request('list');active=data.active;collection=data.collection??'';
      writeRoot=data.write_root;writableRoots=data.writable_roots;scope.value=collection;
      activeLabel.textContent='Active: '+(active||'none');
      return data.names.map(name=>({name,read_only:data.read_only.includes(name)}));},
    edit:(name,row)=>row?request(definitionItem(name)):'',
    save:(name,text)=>change('save',{name,value:text}),
    delete:name=>change('delete',{name})},
    actions:[{label:'Bind to chat',run:name=>change('prompt_bind',name)},
             {label:'Unbind',global:true,run:()=>change('prompt_bind','')}]
  });
  apply.onclick=()=>editor.changeCollection(()=>change('prompt_collection',scope.value.trim()));
}

function appendInline(host,content){
  for(const token of content.split(/(\*\*[^*]+\*\*|`[^`]+`)/g)){
    if(token.startsWith('**')&&token.endsWith('**')){const b=document.createElement('strong');b.textContent=token.slice(2,-2);host.append(b);}
    else if(token.startsWith('`')&&token.endsWith('`')){const c=document.createElement('code');c.textContent=token.slice(1,-1);host.append(c);}
    else host.append(document.createTextNode(token));
  }
}
function renderMessage(host,value){
  // Text-only Markdown subset. Never interpret HTML or execute code.
  const text=String(value??'');
  const chunks=text.split(/(\x60{3}[^\n]*\n[\s\S]*?\x60{3})/g);
  function cells(line){
    const trimmed=line.trim().replace(/^\|/,'').replace(/\|$/,'');
    return trimmed.split(/(?<!\\)\|/).map(cell=>cell.trim().replace(/\\\|/g,'|'));
  }
  for(const chunk of chunks){
    if(chunk.startsWith('\x60\x60\x60')&&chunk.endsWith('\x60\x60\x60')){
      const code=chunk.slice(chunk.indexOf('\n')+1,-3);
      const pre=document.createElement('pre'),body=document.createElement('code'),copy=document.createElement('button');
      body.textContent=code;copy.textContent='Copy code';copy.className='wg-button';
      copy.onclick=async()=>{try{await navigator.clipboard.writeText(code);copy.textContent='Copied';}catch{copy.textContent='Copy failed';}};
      pre.append(body);host.append(copy,pre);continue;
    }
    const lines=chunk.split('\n');
    for(let i=0;i<lines.length;i++){
      const line=lines[i], header=cells(line), divider=i+1<lines.length?cells(lines[i+1]):[];
      if(line.includes('|')&&header.length>=2&&header.length===divider.length&&divider.every(cell=>/^:?-{3,}:?$/.test(cell))){
        const wrap=document.createElement('div'),table=document.createElement('table'),head=document.createElement('thead'),body=document.createElement('tbody');
        wrap.className='wg-table-scroll';table.className='wg-table';
        function row(parent,values,tag){
          const tr=document.createElement('tr');
          values.forEach((value,j)=>{const td=document.createElement(tag);if(tag==='th')td.scope='col';
            td.style.textAlign=divider[j].endsWith(':')?(divider[j].startsWith(':')?'center':'right'):'left';
            appendInline(td,value);tr.append(td);});parent.append(tr);
        }
        row(head,header,'th');i+=1;
        while(i+1<lines.length&&lines[i+1].includes('|')){
          const next=cells(lines[i+1]);if(next.length!==header.length)break;
          row(body,next,'td');i++;
        }
        table.append(head,body);wrap.append(table);host.append(wrap);continue;
      }
      if(!line.trim())continue;
      const heading=/^(#{1,6}) +(.+)$/.exec(line);
      const el=document.createElement(heading?'h'+heading[1].length:'p');
      appendInline(el,heading?heading[2]:line);host.append(el);
    }
  }
}

function mountRoutineEditor(slot,request,prefix){
  mountDefinitionEditor(slot,{
    title:'Routine Editor',maxName:129,newName:prefix,hierarchy:true,
    validateName:name=>!!prefix&&name.startsWith(prefix)&&/^&[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*$/.test(name),
    array:true,routine:true,operations:{
    list:()=>request('list'),
    edit:(name,row)=>row?request(definitionItem(name)):{lines:[],calls:{}},
    save:(name,text)=>request('save',{name,value:text}),
    delete:name=>request('delete',{name})}
  });
}

// Only completed, visible turns from the selected chat history are exported.
export function chatExport(history, format){
  if(!history || typeof history!=='object' || Array.isArray(history))throw Error('Invalid chat history');
  const rows=[];
  for(const key of Object.keys(history).sort((a,b)=>Number(a)-Number(b))){
    const row=history[key];
    if(!/^[1-9][0-9]{0,11}$/.test(key)||!row||row.done!==1||
        typeof row.prompt!=='string'||typeof row.response!=='string')throw Error('Invalid chat turn');
    rows.push({turn:key,role:'user',content:row.prompt},{turn:key,role:'assistant',content:row.response});
  }
  if(format==='jsonl')return {mime:'application/x-ndjson',ext:'jsonl',body:rows.map(row=>JSON.stringify(row)).join('\n')+(rows.length?'\n':'')};
  if(format==='csv'){
    const quote=value=>{
      let text=String(value);
      // Spreadsheet formula protection, including leading control whitespace.
      if(/^[\s\u0000-\u001f]*[=+\-@]/.test(text)||/^[\t\r\n]/.test(text))text="'"+text;
      return '"'+text.replaceAll('"','""')+'"';
    };
    return {mime:'text/csv;charset=utf-8',ext:'csv',body:'turn,role,content\r\n'+rows.map(row=>[row.turn,row.role,row.content].map(quote).join(',')).join('\r\n')+(rows.length?'\r\n':'')};
  }
  if(format==='md'){
    // Indented code blocks keep message text literal, including HTML and fences.
    return {mime:'text/markdown;charset=utf-8',ext:'md',body:rows.map(row=>'## '+row.turn+' - '+row.role+'\n\n'+row.content.replace(/\r\n?/g,'\n').split('\n').map(line=>'    '+line).join('\n')).join('\n\n')+'\n'};
  }
  if(format==='html'){
    const esc=value=>value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
    return {mime:'text/html;charset=utf-8',ext:'html',body:'<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'"><title>Chat history</title><body><h1>Chat history</h1>'+rows.map(row=>'<section><h2>'+row.turn+' - '+row.role+'</h2><pre>'+esc(row.content)+'</pre></section>').join('')+'</body></html>'};
  }
  throw Error('Unsupported export format');
}

function mountChatExport(slot,request){
  const format=document.createElement('select'),button=document.createElement('button'),status=document.createElement('p');
  format.className='wg-select';format.setAttribute('aria-label','Export format');status.setAttribute('role','status');
  for(const [key,title] of [['jsonl','JSONL'],['csv','CSV'],['md','Markdown'],['html','HTML']])format.append(new Option(title,key));
  button.className='wg-button';button.textContent='Export chat';slot.append(format,button,status);
  button.onclick=async()=>{
    if(button.disabled)return;button.disabled=true;
    try{
      const data=chatExport(await request('history'),format.value);
      const url=URL.createObjectURL(new Blob([data.body],{type:data.mime}));
      const link=document.createElement('a');link.href=url;link.download='chat-history.'+data.ext;
      document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
      status.textContent='Export prepared.';
    }catch(error){capture(error,'SITE projector');status.textContent=error.message;}finally{button.disabled=false;}
  };
}

async function siteRequest(route,operation,value){
  const options=value===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(value)};
  return requestJSON('/rest/panel/'+route+'/'+operation, options);
}
function mountRestList(slot,spec){
  const gui=createWebGUI({document,theme:null});
  const toolbar=document.createElement('div'),refresh=gui.button('Refresh',{className:'wg-button'});
  const notice=document.createElement('p'),table=document.createElement('table');
  toolbar.className='wg-row';toolbar.append(refresh,notice);
  notice.setAttribute('role','status');
  table.className='wg-rest-list';slot.classList.add('wg-panel');slot.append(toolbar,table);
  const routes=Object.entries(spec.actions??{}),head=table.createTHead().insertRow(),body=table.createTBody();
  for(const column of spec.columns){const cell=document.createElement('th');cell.textContent=column.label;head.append(cell);}
  if(routes.length){const cell=document.createElement('th');cell.textContent='Actions';head.append(cell);}
  function field(row,path){return path.split('.').reduce((data,key)=>data&&typeof data==='object'&&Object.hasOwn(data,key)?data[key]:undefined,row);}
  let busy=false;
  async function load(){
    if(busy)return;
    busy=true;refresh.disabled=true;
    try{
      const rows=await requestJSON(spec.read);
      if(!Array.isArray(rows))throw Error('REST list response must be an array');
      body.replaceChildren();
      for(const row of rows){
        const tr=body.insertRow(),identity=field(row,spec.key);
        for(const column of spec.columns){const cell=tr.insertCell(),value=field(row,column.key);
          cell.textContent=value==null?'':typeof value==='object'?JSON.stringify(value):String(value);}
        if(routes.length){
          const actions=tr.insertCell();actions.className='wg-rest-actions';
          for(const [label,route] of routes){
            const button=gui.button(label,{className:'wg-button'});
            button.disabled=typeof identity!=='string';
            button.onclick=async()=>{
              if(busy)return;
              busy=true;button.disabled=true;refresh.disabled=true;
              try{
                await requestJSON(route,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(identity)});
                notice.textContent='Action admitted. Refresh for current state.';
              }catch(error){capture(error,'REST list action');notice.textContent=error.message;}
              finally{busy=false;button.disabled=false;refresh.disabled=false;}
            };
            actions.append(button);
          }
        }
      }
      if(!rows.length)notice.textContent='No entries';else notice.textContent='';
    }catch(error){capture(error,'REST list');notice.textContent=error.message;}
    finally{busy=false;refresh.disabled=false;}
  }
  refresh.onclick=load;load();
}
export function mountSiteProjector(slot, spec, resolveProjector) {
  if(spec.kind==='rest_list'){mountRestList(slot,spec);return true;}
  const selected=new URLSearchParams(location.hash.slice(1)).get('chat');
  const route=spec.instance_selection&&selected&&/^[A-Za-z0-9_-]{1,64}$/.test(selected)?spec.route+'.'+selected:spec.route;
  const request=(operation,value)=>siteRequest(route,operation,value);
  if(spec.kind==='button'){
    const gui=createWebGUI({document,theme:null}),button=gui.button(spec.label,{className:'wg-button'});
    slot.classList.add('wg-popup-trigger');slot.append(button);
    gui.bindPopup(button,{host:slot,title:spec.label,onError:error=>capture(error,'SITE popup'),mount:content=>{
      const target=resolveProjector?.(spec.popup.page,spec.popup.panel);
      if(!target)throw Error('Not available');
      if(target.kind==='popup_page')target.mount(content);
      else if(!mountSiteProjector(content,target,resolveProjector))throw Error('Not available');
    }});
    return true;
  }
  if(spec.kind==='chat_export'){mountChatExport(slot,request);return true;}
  if(spec.kind==='provider_alias'){mountProviderEditor(slot,request).open=true;if(spec.queue_aliases)mountQueueAliases(slot,request);return true;}
  if(spec.kind==='prompt_editor'){mountPromptEditor(slot,request);return true;}
  if(spec.kind==='routine_editor'){
    const prefix=spec.instance_selection&&selected?(/^[A-Za-z0-9_]{1,64}$/.test(selected)?'&MM.'+selected+'.':''):spec.routine_prefix;
    mountRoutineEditor(slot,request,prefix);return true;
  }
  if(spec.kind==='chat_navigation'){
    const title=document.createElement('h3'),list=document.createElement('nav'),note=document.createElement('p');
    title.textContent='Chats';slot.classList.add('wg-panel');list.className='wg-nav-stack';slot.append(title,list,note);
    const cell=slot.closest('.we-layout-cell');
    const solo=cell&&cell.parentElement?.children.length>1&&cell.children.length===1;
    let last='',busy=false;
    async function refresh(){if(busy)return;busy=true;try{const rows=await request('chats'),serial=JSON.stringify(rows);
      if(solo)cell.classList.toggle('we-pane-collapsed',rows.length===1&&rows[0].active===true);
      if(serial===last)return;last=serial;list.replaceChildren();
      for(const row of rows){const a=document.createElement('a');a.textContent=row.label;a.className='wg-nav-link';
        a.href=row.id?'/#chat='+encodeURIComponent(row.id):'/';if(row.id)a.onclick=event=>{event.preventDefault();location.hash='chat='+encodeURIComponent(row.id);location.reload();};if(row.active)a.setAttribute('aria-current','page');
        const item=document.createElement('div');item.append(a);list.append(item);
        if(row.deletable){const remove=document.createElement('button');remove.type='button';remove.className='wg-button';remove.textContent='Delete';remove.setAttribute('aria-label','Delete '+row.id);item.append(remove);
          bindDefinitionRemoval(remove,item,{
            describe:()=>({name:row.id,message:'Delete #BOT.'+row.id+' from the chat inventory? History, prompts, routines and MCP definitions remain. Active or dependent bindings must be resolved first.'}),
            remove:async identity=>{
              await request('delete',{name:identity});
              if(row.active){const url=new URL(location.href);url.hash='';history.replaceState(null,'',url);location.reload();return;}
              last='';await refresh();
            },onError:error=>{capture(error,'Chat deletion');note.textContent=error.message;}
          });
        }
      }
      note.textContent='';
    }catch(e){capture(e,'SITE projector');if(solo)cell.classList.remove('we-pane-collapsed');note.textContent=e.message;}finally{busy=false;}}
    refresh();if(spec.instance_selection)setInterval(refresh,1000);
    return true;
  }
  if(spec.kind==='context_meter'){
    const label=document.createElement('span'),meter=document.createElement('progress');meter.setAttribute('aria-label','Context usage');
    slot.classList.add('wg-context-strip');slot.append(label,meter);
    let busy=false;
    async function refresh(){if(busy)return;busy=true;try{const info=await request('context'),m=info.measurement;
      meter.hidden=!m;if(m){meter.max=m.capacity;meter.value=m.used;}
      label.textContent=m?m.used+' / '+m.capacity+' tokens'+(Number.isFinite(m.tokens_per_second)?' | '+m.tokens_per_second.toFixed(1)+' tok/s':'')+(info.stale?' (previous turn)':''):'Context: unknown'+(info.capacity?' / '+info.capacity:'');
    }catch(e){capture(e,'SITE projector');label.textContent=e.message;meter.hidden=true;}finally{busy=false;}}
    refresh();setInterval(refresh,1000);return true;
  }
  if(spec.kind==='tool_editor'||spec.kind==='mcp_editor'){
    mountScopedEditor(slot,request,spec.kind.split('_')[0],spec.command_choices);return true;
  }
  if((spec.kind==='symbolviewer'&&!spec.chat)||spec.kind==='symboleditor'){
    const viewer=spec.kind==='symbolviewer',root=spec.scope,array=spec.array;
    const namespace=['#','
    const options={title:viewer?'Symbol Viewer':'Symbol Editor',hierarchy:spec.hierarchy,
      readOnly:viewer,viewer,refreshMs:viewer?1000:0,maxName:512,array,arrayJSON:array,
      newName:()=>root?(namespace||array?root:root+':'):'',
      validateName:name=>!viewer&&(namespace?name.length>1&&name.startsWith(root):
        name===root||!array&&name.startsWith(root+':')),
      operations:{list:()=>request('list'),
      edit:(name,row)=>row?request(definitionItem(name)):array?[]:null},
      format:value=>viewer&&typeof value==='string'?value:JSON.stringify(value,null,2),
      parse:text=>JSON.parse(text)
    };
    if(!viewer){
      options.operations.save=(name,value,expected,present)=>request('save',{name,value,expected,present});
      options.operations.delete=(name,expected,present)=>request('delete',{name,expected,present});
    }
    mountDefinitionEditor(slot,options);return true;
  }
  if(spec.kind==='symbolviewer'){
    const view=document.createElement('div');slot.classList.add('wg-symbolviewer');view.className='wg-conversation-log';view.setAttribute('role','log');slot.append(view);
    const history=document.createElement('div'),pending=document.createElement('div'),debug=document.createElement('div'),answer=document.createElement('div');
    view.append(history,pending);if(spec.live)view.append(debug,answer);
    const panels=new Map(),notice=document.createElement('small');debug.append(notice);
    let last='',lastPrompt=null,busy=false,again=false,lastAnswer='';
    function message(name,value){
      const entry=document.createElement('div'),title=document.createElement('strong'),body=document.createElement('div');
      entry.className='wg-message';entry.dataset.speaker=name==='You'?'user':'assistant';
      title.textContent=name;renderMessage(body,value);entry.append(title,body);return entry;
    }
    function streamPanel(host,row,policy){
      const box=document.createElement('details'),title=document.createElement('summary'),thoughts=document.createElement('pre'),result=document.createElement('pre'),tools=document.createElement('pre');
      box.className='wg-thinking';title.textContent=row.kind==='qc'?row.command:'Thinking / runtime tools';
      box.append(title,tools,thoughts,result);host.append(box);
      const autoClose=row.kind==='qc'?policy.qc_auto_close:policy.thinking_auto_close;
      const finished=row.done||(row.kind==='q'&&Boolean(row.response));
      box.open=!finished||!autoClose;
      return {box,thoughts,result,tools,finished};
    }
    function fillPanel(panel,row){
      panel.thoughts.hidden=!row.thinking;
      if(panel.thoughts.textContent!==row.thinking)panel.thoughts.textContent=row.thinking;
      const output=row.kind==='qc'?row.response:'';
      panel.result.hidden=!output;if(panel.result.textContent!==output)panel.result.textContent=output;
      const trace=(row.tools??[]).map(event=>event.event==='request'?
        'Round '+(event.round+1)+' - request tools: '+(event.tools.map(tool=>tool.wire+' -> '+tool.symbol).join(', ')||'none'):
        'Round '+(event.round+1)+' - '+event.symbol+' - '+event.status).join('\n');
      panel.tools.hidden=!trace;if(panel.tools.textContent!==trace)panel.tools.textContent=trace;
    }
    function storedDebug(host,row,policy){
      if(!row.debug||!policy)return;
      for(const stage of row.debug.streams){
        if(stage.kind==='q'&&(policy.thinking==='hidden'||!stage.thinking)&&!stage.tools?.length)continue;
        if(stage.kind==='qc'&&policy.qc==='hidden')continue;
        const item={...stage,thinking:stage.kind==='q'&&policy.thinking==='hidden'?'':stage.thinking,done:true};fillPanel(streamPanel(host,item,policy),item);
      }
      if(row.debug.omitted&&policy.qc!=='hidden'){
        const note=document.createElement('small');note.textContent=row.debug.omitted+' stream(s) omitted by the history limit';host.append(note);
      }
    }
    function refreshLive(frame){
      const policy=frame.stream_view,seen=new Set();let response='';
      notice.textContent=frame.omitted?frame.omitted+' earlier stream(s) omitted by the debug limit':'';
      for(const row of frame.streams){
        if(row.kind==='q')response=row.response;
        if(!row.thinking&&!row.tools?.length&&row.kind==='q')continue;
        const id=row.request_id;seen.add(id);
        let panel=panels.get(id);
        const autoClose=row.kind==='qc'?policy.qc_auto_close:policy.thinking_auto_close;
        const finished=row.done||(row.kind==='q'&&Boolean(row.response));
        if(!panel){
          panel=streamPanel(debug,row,policy);panels.set(id,panel);
        }else if(!panel.finished&&finished&&autoClose){
          panel.box.open=false;
        }
        panel.finished=finished;fillPanel(panel,row);
      }
      for(const [id,panel] of panels)if(!seen.has(id)){panel.box.remove();panels.delete(id);}
      if(response!==lastAnswer){lastAnswer=response;answer.replaceChildren();if(response)answer.append(message(spec.role,response));}
    }
    async function refresh(){
      if(busy){again=true;return;}busy=true;
      try{
        let data=await request('symbol'),frame=spec.live?await request('live'):null;
        const prompt=frame?.pending_prompt??null;
        // A terminal receipt can close between these two reads. Re-read only
        // the authoritative history before removing its pending projection.
        if(lastPrompt!==null&&prompt===null)data=await request('symbol');
        const serial=JSON.stringify([data,frame?.stream_view]),atEnd=view.scrollHeight-view.scrollTop-view.clientHeight<48,scrollTop=view.scrollTop;
        if(serial!==last){
          last=serial;history.replaceChildren();
          for(const key of Object.keys(data).sort((a,b)=>Number(a)-Number(b))){
            const row=data[key];history.append(message('You',row.prompt));
            storedDebug(history,row,frame?.stream_view);history.append(message(spec.role,row.response));
          }
        }
        if(prompt!==lastPrompt){
          lastPrompt=prompt;pending.replaceChildren();
          if(prompt!==null)pending.append(message('You',prompt));
        }
        if(frame)refreshLive(frame);
        view.scrollTop=atEnd?view.scrollHeight:scrollTop;
      }catch(error){capture(error,'SITE projector');history.replaceChildren(document.createTextNode(error.message));last='';pending.replaceChildren();lastPrompt=null;answer.replaceChildren();lastAnswer='';}
      finally{busy=false;if(again){again=false;refresh();}}
    }
    if(spec.live)document.addEventListener('aigmos-chat-admitted',refresh);
    refresh();setInterval(refresh,spec.live?350:1000);return true;
  }
  if(spec.kind==='cs'){
    const input=document.createElement('textarea'),send=document.createElement('button'),status=document.createElement('pre');
    const bar=document.createElement('div'),run=document.createElement('button');
    slot.classList.add('wg-cs-panel');bar.className='wg-cs-toolbar';
    input.className='wg-input';input.rows=2;input.setAttribute('aria-label',spec.chat?'Message or CS command':'CS command');
    input.placeholder=spec.chat?'Write a message...':'CS command';
    send.className='wg-button';send.dataset.variant='primary';send.textContent=spec.chat?'Send':'Execute';
    run.className='wg-button';run.textContent='Run CS';run.title='Execute the input as a human CS command';
    status.setAttribute('role','status');slot.append(input,bar,status);
    let picker=null,working=false,polling=false;
    if(spec.prompt_selector){
      picker=document.createElement('select');picker.className='wg-select';picker.setAttribute('aria-label','Prompt');
      picker.append(new Option('No system prompt',''));bar.append(picker);picker.disabled=true;
      async function refreshPrompt(){try{const data=await request('prompts');
        picker.replaceChildren(new Option('No system prompt',''),...data.names.map(name=>new Option(name,name)));
        picker.value=data.active;picker.disabled=false;
      }catch(error){capture(error,'SITE projector');status.textContent=error.message;}}
      refreshPrompt();
      document.addEventListener('aigmos-prompts-changed',refreshPrompt);
      picker.onchange=async()=>{if(working)return;picker.disabled=true;send.disabled=true;run.disabled=true;
        try{await request('prompt_bind',picker.value);}catch(error){capture(error,'SITE projector');status.textContent=error.message;}
        finally{await refreshPrompt();send.disabled=false;run.disabled=false;}};
    }
    bar.append(send);if(spec.chat)bar.append(run);
    const gui=createWebGUI({document,theme:null}),traceButton=gui.button('Routine trace',{className:'wg-button'});
    traceButton.hidden=true;bar.append(traceButton);
    const traceText=gui.h('pre');
    let traceBusy=false,tracePending=false;
    async function refreshTrace(){
      if(traceBusy)return;traceBusy=true;
      try{
        const data=await request('routine_trace');
        tracePending=data.pending;traceButton.hidden=!data.commands.length;
        traceText.textContent=data.commands.join('\n');
      }catch(error){capture(error,'SITE projector');tracePending=false;traceText.textContent=error.message;}
      finally{traceBusy=false;}
    }
    const tracePopup=gui.bindPopup(traceButton,{host:slot,title:'Routine trace',mount:content=>content.append(traceText),onOpen:refreshTrace});
    setInterval(()=>{if(tracePending||tracePopup.dialog?.open)refreshTrace();},1000);
    async function poll(){if(polling||!spec.chat)return;polling=true;try{
      const state=await request('status');
      if(!working&&typeof state==='string'&&state!=='ready'&&status.dataset.turn==='true')status.textContent=state;
    }catch(error){capture(error,'SITE projector');if(status.dataset.turn==='true')status.textContent=error.message;}finally{polling=false;}}
    async function submit(human){
      if(working||!input.value.trim())return;working=true;send.disabled=true;run.disabled=true;
      if(picker)picker.disabled=true;status.dataset.turn='false';
      try{
        if(spec.chat&&!human){await request('send',input.value);status.dataset.turn='true';status.textContent='pending';document.dispatchEvent(new Event('aigmos-chat-admitted'));}
        else {const result=await request('execute',{command:input.value});status.textContent=typeof result==='string'?result:JSON.stringify(result,null,2);}
        input.value='';
      }catch(error){capture(error,'SITE projector');status.textContent=error.message;}
      finally{working=false;send.disabled=false;run.disabled=false;if(picker)picker.disabled=false;}
      refreshTrace();if(!human)poll();
    }
    send.onclick=()=>submit(!spec.chat);run.onclick=()=>submit(true);
    input.onkeydown=event=>{if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)){event.preventDefault();send.click();}};
    if(spec.chat)setInterval(poll,1000);return true;
  }
  if (spec.kind !== 'chat' && spec.kind !== 'chat_settings') return false;
  const settingsOnly=spec.kind==='chat_settings';
  const heading=document.createElement('h2'), history=document.createElement('div'), label=document.createElement('label');
  const input=document.createElement('textarea'), send=document.createElement('button'), status=document.createElement('p');
  heading.textContent=spec.role; input.setAttribute('aria-label','Message'); label.append(input);
  history.setAttribute('role','log'); status.setAttribute('role','status');
  input.rows=4; send.textContent='Send'; send.disabled=true;
  const context=document.createElement('p'), meter=document.createElement('progress');
  context.textContent='Context: unknown'; meter.hidden=true; meter.setAttribute('aria-label','Context usage');
  // A chat projector owns its internal presentation; SITE still chooses its placement.
  const rail=document.createElement('nav'), center=document.createElement('section'), settings=document.createElement('aside');
  const top=document.createElement('header'), composer=document.createElement('div'), toolbar=document.createElement('div');
  const settingsTitle=document.createElement('h3'), railTitle=document.createElement('strong');
  if(!settingsOnly){slot.classList.add('wg-workspace'); slot.closest('.we-shell')?.classList.add('we-workspace-shell');}else{slot.classList.add('wg-settings-panel');} rail.className='wg-workspace-nav'; rail.setAttribute('aria-label','Chat navigation');
  center.className='wg-conversation'; settings.className='wg-workspace-settings'; settings.setAttribute('aria-label','Run settings');
  top.className='wg-conversation-header'; history.className='wg-conversation-log';
  composer.className='wg-composer'; toolbar.className='wg-composer-toolbar';
  railTitle.textContent='AIGMos'; settingsTitle.textContent='Run settings';
  heading.className='wg-conversation-title'; context.className='wg-status'; meter.className='wg-context-meter';
  label.className='wg-field'; input.className='wg-input'; input.placeholder='Write a message...';
  send.className='wg-button'; send.dataset.variant='primary'; status.className='wg-status';
  const chatLink=document.createElement('button'); chatLink.className='wg-button wg-nav-link';
  chatLink.textContent='Chat'; chatLink.onclick=()=>input.focus(); rail.append(railTitle,chatLink);
  const settingsToggle=document.createElement('button'); settingsToggle.className='wg-button';
  settingsToggle.textContent='Settings'; settingsToggle.setAttribute('aria-expanded','true');
  settingsToggle.onclick=()=>{const hidden=slot.classList.toggle('wg-settings-hidden');settingsToggle.setAttribute('aria-expanded',String(!hidden));};
  top.append(context,meter,settingsToggle); composer.append(label,toolbar,status);toolbar.append(send);
  center.append(top,history,composer); settings.append(settingsTitle);
  if(settingsOnly){slot.append(toolbar,settings,status);send.remove();}else{slot.append(rail,center,settings);}

  let busy=false, loading=false, modelChanging=false, last='';
  function editorLink(box,title){
    const button=document.createElement('button');button.className='wg-button wg-nav-link';button.textContent=title;
    button.onclick=()=>{slot.classList.remove('wg-settings-hidden');settingsToggle.setAttribute('aria-expanded','true');box.open=true;box.scrollIntoView({block:'nearest'});};
    box.classList.add('wg-settings-section');rail.append(button);
  }
  if(spec.provider_editor)editorLink(mountProviderEditor(settings,request),'Provider aliases');
  for(const mode of spec.definition_editors??[]){
    const box=document.createElement('details'), summary=document.createElement('summary');
    summary.textContent=mode==='tool'?'Tool Editor':'MCP Editor';
    box.append(summary);settings.append(box);editorLink(box,summary.textContent);
    box.ontoggle=()=>{if(box.open){box.ontoggle=null;mountScopedEditor(box,request,mode);}};
  }
  if(spec.stream_settings){
    const routineSection=document.createElement('details'),routineTitle=document.createElement('summary'),routine=document.createElement('select'),
      routineSave=document.createElement('button'),routineNote=document.createElement('p');
    routineSection.className='wg-settings-section';routineSection.open=true;routineTitle.textContent='Chat routine';
    routine.className='wg-select';routine.setAttribute('aria-label','Parent chat routine');
    routineSave.className='wg-button';routineSave.textContent='Apply routine';routineSave.disabled=true;
    routineNote.setAttribute('role','status');
    routineSection.append(routineTitle,routine,routineSave,routineNote);settings.append(routineSection);
    async function readRoutine(){try{
      const data=await request('routine_selection');
      routine.replaceChildren(new Option('Direct Q (no parent routine)',''),...data.routines.map(ref=>new Option(ref,ref)));
      if(data.active&&!data.routines.includes(data.active))routine.append(new Option(data.active+' (missing)',data.active));
      routine.value=data.active;routineSave.disabled=false;
      routineNote.textContent='The parent routine must end with the selected chat Q command.';
    }catch(error){capture(error,'SITE projector');routineNote.textContent=error.message;}}
    routineSave.onclick=async()=>{routineSave.disabled=true;try{
      await request('routine_selection',routine.value);routineNote.textContent='Selected for the next message.';
    }catch(error){capture(error,'SITE projector');routineNote.textContent=error.message;}finally{routineSave.disabled=false;}};
    readRoutine();
    const box=document.createElement('details'),title=document.createElement('summary'),note=document.createElement('p'),save=document.createElement('button');
    box.className='wg-settings-section';box.open=true;title.textContent='Chat streams';box.append(title);
    const fields={};
    for(const [key,label,choices] of [['response','Chat answer',['live','after']],['thinking','Thinking',['live','after','hidden']],['qc','QC routine debug',['live','after','hidden']]]){
      const control=document.createElement('select'),line=document.createElement('label');
      control.className='wg-select';control.append(...choices.map(value=>new Option({live:'Live',after:'After completion',hidden:'Hidden'}[value],value)));
      line.className='wg-field';line.textContent=label;line.append(control);box.append(line);fields[key]=control;
    }
    for(const [key,label] of [['thinking_auto_close','Close thinking automatically'],['qc_auto_close','Close QC debug automatically']]){
      const control=document.createElement('input'),line=document.createElement('label');control.type='checkbox';
      line.append(control,document.createTextNode(label));box.append(line);fields[key]=control;
    }
    save.className='wg-button';save.textContent='Apply chat stream settings';save.disabled=true;note.setAttribute('role','status');box.append(save,note);settings.append(box);
    async function readStreams(){try{const data=await request('stream_settings');for(const [key,control] of Object.entries(fields)){
      if(control.type==='checkbox')control.checked=data[key]===true;else control.value=data[key];}save.disabled=false;
      }catch(error){capture(error,'SITE projector');note.textContent=error.message;}}
    save.onclick=async()=>{save.disabled=true;try{
      await request('stream_settings',Object.fromEntries(Object.entries(fields).map(([key,control])=>[key,control.type==='checkbox'?control.checked:control.value])));
      note.textContent='Saved for this chat.';document.dispatchEvent(new Event('aigmos-chat-admitted'));
    }catch(error){capture(error,'SITE projector');note.textContent=error.message;}finally{save.disabled=false;}};
    readStreams();
  }
  if(spec.model_selector){
    const box=document.createElement('details'), summary=document.createElement('summary');
    const panel=document.createElement('div'), list=document.createElement('div'), search=document.createElement('input');
    const provider=document.createElement('select'), providerLabel=document.createElement('label'), note=document.createElement('p');
    const options=document.createElement('details'), optionsTitle=document.createElement('summary');
    const ctx=document.createElement('input'), budget=document.createElement('input'), apply=document.createElement('button');
    const ctxLabel=document.createElement('label'), budgetLabel=document.createElement('label'), optionNote=document.createElement('p');
    const sampling={},flags={};
    for(const [key,title] of (spec.stream_settings?[['stream','Native stream transport'],['think','Model thinking']]:[['stream','Stream response'],['think','Thinking'],['view_thinking','Show thinking stream']])){
      const label=document.createElement('label'),input=document.createElement('input');
      input.type='checkbox';label.append(input,document.createTextNode(title));flags[key]={input,label};
    }
    function syncFlags(){
      const show=flags.view_thinking?.input;
      if(!show)return;
      show.disabled=working||!flags.stream.input.checked||!flags.think.input.checked;
      if(!flags.stream.input.checked||!flags.think.input.checked)show.checked=false;
    }
    flags.stream.input.onchange=flags.think.input.onchange=syncFlags;
    for(const [key,min,max] of [['temperature',0,2],['top_p',0,1],['presence_penalty',-2,2]]){
      const label=document.createElement('label'),input=document.createElement('input');label.textContent=key;
      input.type='number';input.min=min;input.max=max;input.step='0.05';input.className='wg-input';input.placeholder='Provider default';
      label.append(input);sampling[key]={input,label};
    }
    box.className='wg-picker'; summary.className='wg-picker-trigger'; summary.textContent='Select model';
    panel.className='wg-picker-panel wg-stack'; list.className='wg-choice-list';
    search.className='wg-input'; search.type='search'; search.placeholder='Search installed models'; search.setAttribute('aria-label','Search installed models');
    provider.className='wg-select'; providerLabel.className='wg-field';providerLabel.textContent='Provider';providerLabel.append(provider);
    note.className='wg-status';note.setAttribute('role','status');optionNote.className='wg-status';optionNote.setAttribute('role','status');
    list.setAttribute('aria-label','Installed models');
    panel.append(providerLabel,search,list,note);box.append(summary,panel);toolbar.prepend(box);
    optionsTitle.textContent='Model parameters';options.className='wg-settings-section';options.open=true;
    ctx.type='number';ctx.min=1;ctx.max=16777216;ctx.className='wg-input';ctxLabel.className='wg-field';ctxLabel.textContent='Context capacity';ctxLabel.append(ctx);
    budget.type='number';budget.min=1;budget.max=1048576;budget.className='wg-input';budgetLabel.className='wg-field';budgetLabel.textContent='Output token limit';budgetLabel.append(budget);
    apply.className='wg-button';apply.textContent='Apply parameters';apply.disabled=true;
    options.append(optionsTitle,ctxLabel,budgetLabel,...Object.values(sampling).map(row=>row.label),...Object.values(flags).map(row=>row.label),apply,optionNote);settings.prepend(options);settings.prepend(settingsTitle);
    let selected=null, rows=[], working=false;
    function setWorking(value){
      working=value;provider.disabled=value;search.disabled=value;ctx.disabled=value;budget.disabled=value;
      for(const row of Object.values(flags))row.input.disabled=value;
      syncFlags();apply.disabled=value||!selected;render();
    }
    function render(){
      const term=search.value.trim().toLowerCase();
      const matches=rows.filter(row=>[row.name,row.family,row.parameter_size,row.quantization].filter(Boolean).join(' ').toLowerCase().includes(term));
      list.replaceChildren();
      for(const row of matches){
        const button=document.createElement('button'), title=document.createElement('strong'), meta=document.createElement('small');
        button.type='button';button.className='wg-choice';button.disabled=working;
        button.setAttribute('aria-pressed',String(selected?.provider===provider.value&&selected?.model===row.name));
        title.textContent=row.name;
        meta.textContent=[row.parameter_size,row.quantization,Number.isFinite(row.size_bytes)?(row.size_bytes/1073741824).toFixed(2)+' GiB':''].filter(Boolean).join(' / ');
        button.append(title);if(meta.textContent)button.append(meta);
        button.onclick=()=>selectModel(provider.value,row.name,selected.capacity,selected.max_tokens,note,true);
        list.append(button);
      }
      if(!matches.length&&!working){const empty=document.createElement('small');empty.textContent=rows.length?'No matching models':'No installed models';list.append(empty);}
    }
    function showSelected(data){
      selected=data;summary.textContent=data.model+' / '+data.provider;
      ctx.value=data.capacity;budget.value=data.max_tokens;
      for(const [key,row] of Object.entries(sampling))row.input.value=key==='presence_penalty'?(data.presence_penalty??0):(data.sampling?.[key]??'');
      for(const [key,row] of Object.entries(flags))row.input.checked=data[key]===true;
      syncFlags();
    }
    async function readModels(){
      if(working)return;
      setWorking(true);note.textContent='Reading installed models...';
      try{
        const data=await request('model');
        showSelected(data);provider.replaceChildren(...data.providers.map(alias=>new Option(alias,alias)));
        provider.value=data.provider;rows=data.catalog;
        note.textContent=data.inventory_available?(rows.some(row=>row.name===data.model)?'':'Active model not installed'):'Provider inventory unavailable';
      }catch(error){capture(error,'SITE projector');rows=[];note.textContent=error.message;}
      finally{setWorking(false);}
    }
    box.ontoggle=()=>{if(box.open)readModels();};
    search.oninput=render;
    provider.onchange=async()=>{
      if(working)return;
      rows=[];setWorking(true);note.textContent='Reading installed models...';
      try{rows=await request('catalog-'+provider.value);note.textContent='';}
      catch(error){capture(error,'SITE projector');note.textContent=error.message;}
      finally{setWorking(false);}
    };
    async function selectModel(alias,model,capacity,max,message,close){
      if(working||busy||modelChanging||!selected)return;
      if(!alias||!model||!Number.isInteger(capacity)||!Number.isInteger(max)||
         capacity<1||capacity>16777216||max<1||max>1048576||max>capacity){
        message.textContent='Invalid context or output limit';return;
      }
      modelChanging=true;send.disabled=true;setWorking(true);
      try{
        const params={};
        for(const [key,row] of Object.entries(sampling)){
          if(row.input.value==='')continue;
          const val=Number(row.input.value);
          if(!Number.isFinite(val)||val<Number(row.input.min)||val>Number(row.input.max))throw Error('Invalid '+key);
          params[key]=val;
        }
        const streamFlags=Object.fromEntries(Object.entries(flags).map(([key,row])=>[key,row.input.checked]));
        if(spec.stream_settings)streamFlags.view_thinking=false;
        await request('model_select',{provider:alias,model,num_ctx:capacity,max_tokens:max,...params,...streamFlags});
        showSelected({...selected,...streamFlags,provider:alias,model,capacity,max_tokens:max,sampling:params,presence_penalty:params.presence_penalty??0});
        meter.hidden=true;context.textContent='Context: unknown';
        message.textContent='Selected for next turn; history retained.';
        if(close)box.open=false;
      }catch(error){capture(error,'SITE projector');message.textContent=error.message;}
      finally{modelChanging=false;setWorking(false);await refresh();}
    }
    apply.onclick=()=>{if(selected)selectModel(selected.provider,selected.model,Number(ctx.value),Number(budget.value),optionNote,false);};
    readModels();
  }
  async function refresh(){
    const dialog=slot.closest('dialog');
    if(loading||busy||(dialog&&!dialog.open))return;
    loading=true;
    try{
      const state=await request('status'), rows=settingsOnly?{}:await request('history'), info=await request('context');
      const usage=info.measurement;
      meter.hidden=!usage;
      if(usage){
        meter.max=usage.capacity; meter.value=usage.used;
        context.textContent=usage.model+' | Context: '+usage.used+'/'+usage.capacity+' tokens ('+
          (100*usage.used/usage.capacity).toFixed(1)+'%), '+usage.remaining+' remaining'+
          (info.stale?' | previous turn':' | last inference');
      }else{
        context.textContent=(info.model?info.model+' | ':'')+'Context: unknown'+
          (info.capacity?' / configured '+info.capacity:'');
      }
      const serial=JSON.stringify(rows);
      if(serial!==last){
        history.replaceChildren();
        for(const key of Object.keys(rows).sort((a,b)=>Number(a)-Number(b))){
          for(const [name,value] of [['You',rows[key].prompt],[spec.role,rows[key].response]]){
            const entry=document.createElement('div'), title=document.createElement('strong'), body=document.createElement('p');
            entry.className='wg-message';entry.dataset.speaker=name==='You'?'user':'assistant';
            title.textContent=name; body.textContent=value; entry.append(title,body); history.append(entry);
          }
        }
        last=serial;history.scrollTop=history.scrollHeight;
      }
      status.textContent=state;
      send.disabled=(!spec.instance_selection&&state==='pending')||modelChanging;
    }catch(error){capture(error,'SITE projector');status.textContent=error.message; send.disabled=true;}
    finally{loading=false;}
  }
  send.onclick=async()=>{
    if(busy||modelChanging||!input.value.trim())return;
    busy=true; send.disabled=true; status.textContent='Sending...';
    try{await request('send',input.value); input.value='';}
    catch(error){capture(error,'SITE projector');status.textContent=error.message;}
    finally{busy=false;await refresh();}
  };
  input.onkeydown=event=>{if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)){event.preventDefault();if(!send.disabled)send.click();}};
  refresh();setInterval(refresh,1000);return true;
}
"""


def project_rest_panels(specs, read_admitted, action_admitted):
    """Project declarative REST list panels, with no business operations.
 
    The caller supplies admission from the selected EXP and event bindings.
    This is SITE geometry/binding projection, not REST dispatch.
    """
    import re
    field = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*\Z")
    projectors = {}
    for page, panels in specs.items():
        projectors[page] = {}
        for kind, panel, attrs in panels:
            if kind != "rest_list":
                raise ValueError("Unselected canonical REST panel: " + kind)
            actions = {key[7:]: value for key, value in attrs.items() if key.startswith("action.")}
            if (set(attrs) - {"read", "key", "columns"} - {"action." + label for label in actions}
                    or not {"read", "key", "columns"}.issubset(attrs)
                    or not field.fullmatch(attrs["key"]) or not read_admitted(attrs["read"])
                    or len(actions) > 8
                    or any(not 1 <= len(label) <= 32 or not action_admitted(route)
                           for label, route in actions.items())):
                raise ValueError("Unadmitted REST list binding")
            columns = []
            for entry in attrs["columns"].split(","):
                key, sep, label = entry.partition(":")
                if not sep or not field.fullmatch(key) or not 1 <= len(label) <= 40:
                    raise ValueError("Invalid REST list column")
                columns.append({"key": key, "label": label})
            if not 1 <= len(columns) <= 12 or len({row["key"] for row in columns}) != len(columns):
                raise ValueError("Invalid REST list columns")
            projectors[page][panel] = {"kind": "rest_list", "read": attrs["read"],
                "key": attrs["key"], "columns": columns, "actions": actions}
    return projectors


def site_assets(site, *, projectors=None, package_style=None, diagnostics=False):
    """Serialize a trusted public projection; not raw templates or STATE."""
    if type(site) is not dict or set(site) != {"tree", "layouts"}:
        raise ValueError("Invalid public SITE projection")
    tree, layouts = site["tree"], site["layouts"]
    if tree is None or type(layouts) is not dict:
        raise ValueError("No published SITE pages")
    paths = set()

    def visit(node):
        path = node["path"]
        if (path in paths or path == "/lib" or path == "/style" or
                path.startswith(("/lib/", "/style/", "/rest/")) or path == "/rest"):
            raise ValueError("Reserved or duplicate SITE route")
        paths.add(path)
        for child in node["children"]:
            visit(child)

    visit(tree)
    if set(layouts) != paths or "/" not in paths:
        raise ValueError("Incomplete public SITE projection")
    # JSON string literal passed to JSON.parse avoids JS object-literal
    # semantics. It is an external module, never interpolated into HTML.
    payload = json.dumps(dict(site, projectors=projectors or {}), ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    data = ("export default JSON.parse(" + json.dumps(payload) + ");\n").encode("ascii")
    shell = _SITE_INDEX
    if diagnostics is True:
        shell = shell.replace(b'src="/lib/webengine/diagnostics.js"',
                              b'src="/lib/webengine/diagnostics.js" data-backend-errors="true"', 1)
    style_assets = {}
    if package_style is not None:
        module, css = package_style
        if (type(module) is not str or not 1 <= len(module) <= 64
                or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in module)
                or type(css) is not bytes or len(css) > 65536):
            raise ValueError("Invalid selected package style")
        route = "/module-style/" + module + ".css"
        if route in paths:
            raise ValueError("Conflicting package style URL")
        link = ('<link rel="stylesheet" href="' + route + '">').encode("ascii")
        shell = shell.replace(b"</head>", link + b"</head>", 1)
        style_assets[route] = (_CSS, css)
    assets = {path: (_HTML, shell) for path in paths}
    assets.update(style_assets)
    assets["/lib/webengine/site-data.js"] = (_JS, data)
    assets["/lib/webengine/site-front.js"] = (_JS, _SITE_FRONT)
    assets["/lib/webengine/site-projectors.js"] = (_JS, _SITE_PROJECTORS)
    return validate_public_assets(assets)


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _reply(self, status, mime, body):
        self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "connect-src 'self'; object-src 'none'; frame-ancestors 'none'; "
                         "base-uri 'none'; form-action 'none'")
        self.send_header("Connection", "close")
        self.end_headers()
        if getattr(self, "command", None) != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        self._reply(code, "text/plain; charset=utf-8", b"Request rejected")

    def _read(self):
        # This is public HTTP, never an authenticated or CS transport.
        if (self.headers.get_all("Authorization") or
                self.headers.get_all("Transfer-Encoding") or
                self.headers.get_all("Content-Length")):
            return self.send_error(400)
        request = self.requestline.split()
        if len(request) != 3 or request[1] != self.path:
            return self.send_error(400)
        asset = self.server.assets.get(self.path)
        if asset is None:
            return self.send_error(404)
        self._reply(200, *asset)

    do_GET = _read
    do_HEAD = _read

    def do_POST(self):
        self.send_error(405)


class WebEngineBinding(PublicHTTPBinding):
    """One public WebEngine endpoint. Does not start until Expose starts it."""
    def __init__(self, source_root, bind_ip, port, errors, selected_pages=None,
                 site_provider=None):
        if (type(bind_ip) is not str or ipaddress.ip_address(bind_ip).version != 4
                or type(port) is not int or not 1 <= port <= 65535):
            raise ValueError("Invalid WebEngine endpoint")
        self._source, self._bind, self._port = source_root, bind_ip, port
        self._errors = errors
        self._pages = None if selected_pages is None else validate_public_assets(selected_pages)
        if site_provider is not None and not callable(site_provider):
            raise ValueError("Invalid public SITE provider")
        self._site_provider = site_provider
        self._server = self._thread = None

    def declared_endpoint(self):
        return {"bind_ip": self._bind, "port": self._port, "transport": "tcp",
                "scheme": "http", "service": "webengine", "authenticated": False}

    def start(self):
        if self._server is not None:
            self._errors.fail("WEBENGINE_LIFECYCLE", "WebEngine already active", "EXPOSE")
        try:
            site = self._site_provider() if self._site_provider is not None else None
            assets = public_assets(self._source, self._pages, site)
        except (OSError, ValueError):
            self._errors.fail("WEBENGINE_ASSETS", "Selected public WebEngine assets unavailable", "EXPOSE")
        try:
            server = PublicHTTPServer((self._bind, self._port), _Handler)
        except OSError as error:
            detail = (f" (errno {error.errno}: {os.strerror(error.errno)})"
                      if type(error.errno) is int else "")
            self._errors.fail("WEBENGINE_BIND",
                              f"WebEngine HTTP bind failed at {self._bind}:{self._port}" + detail,
                              "EXPOSE")
        server.assets = assets
        self._start_public(server, "webengine")
,'&'].includes(root);
    const options={title:viewer?'Symbol Viewer':'Symbol Editor',hierarchy:spec.hierarchy,
      readOnly:viewer,viewer,refreshMs:viewer?1000:0,maxName:512,array,arrayJSON:array,
      newName:()=>root?(array?root:root+':'):'',
      validateName:name=>!viewer&&(name===root||!array&&name.startsWith(root+':')),
      operations:{list:()=>request('list'),
      edit:(name,row)=>row?request(definitionItem(name)):array?[]:null},
      format:value=>viewer&&typeof value==='string'?value:JSON.stringify(value,null,2),
      parse:text=>JSON.parse(text)
    };
    if(!viewer){
      options.operations.save=(name,value,expected,present)=>request('save',{name,value,expected,present});
      options.operations.delete=(name,expected,present)=>request('delete',{name,expected,present});
    }
    mountDefinitionEditor(slot,options);return true;
  }
  if(spec.kind==='symbolviewer'){
    const view=document.createElement('div');slot.classList.add('wg-symbolviewer');view.className='wg-conversation-log';view.setAttribute('role','log');slot.append(view);
    const history=document.createElement('div'),pending=document.createElement('div'),debug=document.createElement('div'),answer=document.createElement('div');
    view.append(history,pending);if(spec.live)view.append(debug,answer);
    const panels=new Map(),notice=document.createElement('small');debug.append(notice);
    let last='',lastPrompt=null,busy=false,again=false,lastAnswer='';
    function message(name,value){
      const entry=document.createElement('div'),title=document.createElement('strong'),body=document.createElement('div');
      entry.className='wg-message';entry.dataset.speaker=name==='You'?'user':'assistant';
      title.textContent=name;renderMessage(body,value);entry.append(title,body);return entry;
    }
    function streamPanel(host,row,policy){
      const box=document.createElement('details'),title=document.createElement('summary'),thoughts=document.createElement('pre'),result=document.createElement('pre'),tools=document.createElement('pre');
      box.className='wg-thinking';title.textContent=row.kind==='qc'?row.command:'Thinking / runtime tools';
      box.append(title,tools,thoughts,result);host.append(box);
      const autoClose=row.kind==='qc'?policy.qc_auto_close:policy.thinking_auto_close;
      const finished=row.done||(row.kind==='q'&&Boolean(row.response));
      box.open=!finished||!autoClose;
      return {box,thoughts,result,tools,finished};
    }
    function fillPanel(panel,row){
      panel.thoughts.hidden=!row.thinking;
      if(panel.thoughts.textContent!==row.thinking)panel.thoughts.textContent=row.thinking;
      const output=row.kind==='qc'?row.response:'';
      panel.result.hidden=!output;if(panel.result.textContent!==output)panel.result.textContent=output;
      const trace=(row.tools??[]).map(event=>event.event==='request'?
        'Round '+(event.round+1)+' - request tools: '+(event.tools.map(tool=>tool.wire+' -> '+tool.symbol).join(', ')||'none'):
        'Round '+(event.round+1)+' - '+event.symbol+' - '+event.status).join('\n');
      panel.tools.hidden=!trace;if(panel.tools.textContent!==trace)panel.tools.textContent=trace;
    }
    function storedDebug(host,row,policy){
      if(!row.debug||!policy)return;
      for(const stage of row.debug.streams){
        if(stage.kind==='q'&&(policy.thinking==='hidden'||!stage.thinking)&&!stage.tools?.length)continue;
        if(stage.kind==='qc'&&policy.qc==='hidden')continue;
        const item={...stage,thinking:stage.kind==='q'&&policy.thinking==='hidden'?'':stage.thinking,done:true};fillPanel(streamPanel(host,item,policy),item);
      }
      if(row.debug.omitted&&policy.qc!=='hidden'){
        const note=document.createElement('small');note.textContent=row.debug.omitted+' stream(s) omitted by the history limit';host.append(note);
      }
    }
    function refreshLive(frame){
      const policy=frame.stream_view,seen=new Set();let response='';
      notice.textContent=frame.omitted?frame.omitted+' earlier stream(s) omitted by the debug limit':'';
      for(const row of frame.streams){
        if(row.kind==='q')response=row.response;
        if(!row.thinking&&!row.tools?.length&&row.kind==='q')continue;
        const id=row.request_id;seen.add(id);
        let panel=panels.get(id);
        const autoClose=row.kind==='qc'?policy.qc_auto_close:policy.thinking_auto_close;
        const finished=row.done||(row.kind==='q'&&Boolean(row.response));
        if(!panel){
          panel=streamPanel(debug,row,policy);panels.set(id,panel);
        }else if(!panel.finished&&finished&&autoClose){
          panel.box.open=false;
        }
        panel.finished=finished;fillPanel(panel,row);
      }
      for(const [id,panel] of panels)if(!seen.has(id)){panel.box.remove();panels.delete(id);}
      if(response!==lastAnswer){lastAnswer=response;answer.replaceChildren();if(response)answer.append(message(spec.role,response));}
    }
    async function refresh(){
      if(busy){again=true;return;}busy=true;
      try{
        let data=await request('symbol'),frame=spec.live?await request('live'):null;
        const prompt=frame?.pending_prompt??null;
        // A terminal receipt can close between these two reads. Re-read only
        // the authoritative history before removing its pending projection.
        if(lastPrompt!==null&&prompt===null)data=await request('symbol');
        const serial=JSON.stringify([data,frame?.stream_view]),atEnd=view.scrollHeight-view.scrollTop-view.clientHeight<48,scrollTop=view.scrollTop;
        if(serial!==last){
          last=serial;history.replaceChildren();
          for(const key of Object.keys(data).sort((a,b)=>Number(a)-Number(b))){
            const row=data[key];history.append(message('You',row.prompt));
            storedDebug(history,row,frame?.stream_view);history.append(message(spec.role,row.response));
          }
        }
        if(prompt!==lastPrompt){
          lastPrompt=prompt;pending.replaceChildren();
          if(prompt!==null)pending.append(message('You',prompt));
        }
        if(frame)refreshLive(frame);
        view.scrollTop=atEnd?view.scrollHeight:scrollTop;
      }catch(error){capture(error,'SITE projector');history.replaceChildren(document.createTextNode(error.message));last='';pending.replaceChildren();lastPrompt=null;answer.replaceChildren();lastAnswer='';}
      finally{busy=false;if(again){again=false;refresh();}}
    }
    if(spec.live)document.addEventListener('aigmos-chat-admitted',refresh);
    refresh();setInterval(refresh,spec.live?350:1000);return true;
  }
  if(spec.kind==='cs'){
    const input=document.createElement('textarea'),send=document.createElement('button'),status=document.createElement('pre');
    const bar=document.createElement('div'),run=document.createElement('button');
    slot.classList.add('wg-cs-panel');bar.className='wg-cs-toolbar';
    input.className='wg-input';input.rows=2;input.setAttribute('aria-label',spec.chat?'Message or CS command':'CS command');
    input.placeholder=spec.chat?'Write a message...':'CS command';
    send.className='wg-button';send.dataset.variant='primary';send.textContent=spec.chat?'Send':'Execute';
    run.className='wg-button';run.textContent='Run CS';run.title='Execute the input as a human CS command';
    status.setAttribute('role','status');slot.append(input,bar,status);
    let picker=null,working=false,polling=false;
    if(spec.prompt_selector){
      picker=document.createElement('select');picker.className='wg-select';picker.setAttribute('aria-label','Prompt');
      picker.append(new Option('No system prompt',''));bar.append(picker);picker.disabled=true;
      async function refreshPrompt(){try{const data=await request('prompts');
        picker.replaceChildren(new Option('No system prompt',''),...data.names.map(name=>new Option(name,name)));
        picker.value=data.active;picker.disabled=false;
      }catch(error){capture(error,'SITE projector');status.textContent=error.message;}}
      refreshPrompt();
      document.addEventListener('aigmos-prompts-changed',refreshPrompt);
      picker.onchange=async()=>{if(working)return;picker.disabled=true;send.disabled=true;run.disabled=true;
        try{await request('prompt_bind',picker.value);}catch(error){capture(error,'SITE projector');status.textContent=error.message;}
        finally{await refreshPrompt();send.disabled=false;run.disabled=false;}};
    }
    bar.append(send);if(spec.chat)bar.append(run);
    const gui=createWebGUI({document,theme:null}),traceButton=gui.button('Routine trace',{className:'wg-button'});
    traceButton.hidden=true;bar.append(traceButton);
    const traceText=gui.h('pre');
    let traceBusy=false,tracePending=false;
    async function refreshTrace(){
      if(traceBusy)return;traceBusy=true;
      try{
        const data=await request('routine_trace');
        tracePending=data.pending;traceButton.hidden=!data.commands.length;
        traceText.textContent=data.commands.join('\n');
      }catch(error){capture(error,'SITE projector');tracePending=false;traceText.textContent=error.message;}
      finally{traceBusy=false;}
    }
    const tracePopup=gui.bindPopup(traceButton,{host:slot,title:'Routine trace',mount:content=>content.append(traceText),onOpen:refreshTrace});
    setInterval(()=>{if(tracePending||tracePopup.dialog?.open)refreshTrace();},1000);
    async function poll(){if(polling||!spec.chat)return;polling=true;try{
      const state=await request('status');
      if(!working&&typeof state==='string'&&state!=='ready'&&status.dataset.turn==='true')status.textContent=state;
    }catch(error){capture(error,'SITE projector');if(status.dataset.turn==='true')status.textContent=error.message;}finally{polling=false;}}
    async function submit(human){
      if(working||!input.value.trim())return;working=true;send.disabled=true;run.disabled=true;
      if(picker)picker.disabled=true;status.dataset.turn='false';
      try{
        if(spec.chat&&!human){await request('send',input.value);status.dataset.turn='true';status.textContent='pending';document.dispatchEvent(new Event('aigmos-chat-admitted'));}
        else {const result=await request('execute',{command:input.value});status.textContent=typeof result==='string'?result:JSON.stringify(result,null,2);}
        input.value='';
      }catch(error){capture(error,'SITE projector');status.textContent=error.message;}
      finally{working=false;send.disabled=false;run.disabled=false;if(picker)picker.disabled=false;}
      refreshTrace();if(!human)poll();
    }
    send.onclick=()=>submit(!spec.chat);run.onclick=()=>submit(true);
    input.onkeydown=event=>{if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)){event.preventDefault();send.click();}};
    if(spec.chat)setInterval(poll,1000);return true;
  }
  if (spec.kind !== 'chat' && spec.kind !== 'chat_settings') return false;
  const settingsOnly=spec.kind==='chat_settings';
  const heading=document.createElement('h2'), history=document.createElement('div'), label=document.createElement('label');
  const input=document.createElement('textarea'), send=document.createElement('button'), status=document.createElement('p');
  heading.textContent=spec.role; input.setAttribute('aria-label','Message'); label.append(input);
  history.setAttribute('role','log'); status.setAttribute('role','status');
  input.rows=4; send.textContent='Send'; send.disabled=true;
  const context=document.createElement('p'), meter=document.createElement('progress');
  context.textContent='Context: unknown'; meter.hidden=true; meter.setAttribute('aria-label','Context usage');
  // A chat projector owns its internal presentation; SITE still chooses its placement.
  const rail=document.createElement('nav'), center=document.createElement('section'), settings=document.createElement('aside');
  const top=document.createElement('header'), composer=document.createElement('div'), toolbar=document.createElement('div');
  const settingsTitle=document.createElement('h3'), railTitle=document.createElement('strong');
  if(!settingsOnly){slot.classList.add('wg-workspace'); slot.closest('.we-shell')?.classList.add('we-workspace-shell');}else{slot.classList.add('wg-settings-panel');} rail.className='wg-workspace-nav'; rail.setAttribute('aria-label','Chat navigation');
  center.className='wg-conversation'; settings.className='wg-workspace-settings'; settings.setAttribute('aria-label','Run settings');
  top.className='wg-conversation-header'; history.className='wg-conversation-log';
  composer.className='wg-composer'; toolbar.className='wg-composer-toolbar';
  railTitle.textContent='AIGMos'; settingsTitle.textContent='Run settings';
  heading.className='wg-conversation-title'; context.className='wg-status'; meter.className='wg-context-meter';
  label.className='wg-field'; input.className='wg-input'; input.placeholder='Write a message...';
  send.className='wg-button'; send.dataset.variant='primary'; status.className='wg-status';
  const chatLink=document.createElement('button'); chatLink.className='wg-button wg-nav-link';
  chatLink.textContent='Chat'; chatLink.onclick=()=>input.focus(); rail.append(railTitle,chatLink);
  const settingsToggle=document.createElement('button'); settingsToggle.className='wg-button';
  settingsToggle.textContent='Settings'; settingsToggle.setAttribute('aria-expanded','true');
  settingsToggle.onclick=()=>{const hidden=slot.classList.toggle('wg-settings-hidden');settingsToggle.setAttribute('aria-expanded',String(!hidden));};
  top.append(context,meter,settingsToggle); composer.append(label,toolbar,status);toolbar.append(send);
  center.append(top,history,composer); settings.append(settingsTitle);
  if(settingsOnly){slot.append(toolbar,settings,status);send.remove();}else{slot.append(rail,center,settings);}

  let busy=false, loading=false, modelChanging=false, last='';
  function editorLink(box,title){
    const button=document.createElement('button');button.className='wg-button wg-nav-link';button.textContent=title;
    button.onclick=()=>{slot.classList.remove('wg-settings-hidden');settingsToggle.setAttribute('aria-expanded','true');box.open=true;box.scrollIntoView({block:'nearest'});};
    box.classList.add('wg-settings-section');rail.append(button);
  }
  if(spec.provider_editor)editorLink(mountProviderEditor(settings,request),'Provider aliases');
  for(const mode of spec.definition_editors??[]){
    const box=document.createElement('details'), summary=document.createElement('summary');
    summary.textContent=mode==='tool'?'Tool Editor':'MCP Editor';
    box.append(summary);settings.append(box);editorLink(box,summary.textContent);
    box.ontoggle=()=>{if(box.open){box.ontoggle=null;mountScopedEditor(box,request,mode);}};
  }
  if(spec.stream_settings){
    const routineSection=document.createElement('details'),routineTitle=document.createElement('summary'),routine=document.createElement('select'),
      routineSave=document.createElement('button'),routineNote=document.createElement('p');
    routineSection.className='wg-settings-section';routineSection.open=true;routineTitle.textContent='Chat routine';
    routine.className='wg-select';routine.setAttribute('aria-label','Parent chat routine');
    routineSave.className='wg-button';routineSave.textContent='Apply routine';routineSave.disabled=true;
    routineNote.setAttribute('role','status');
    routineSection.append(routineTitle,routine,routineSave,routineNote);settings.append(routineSection);
    async function readRoutine(){try{
      const data=await request('routine_selection');
      routine.replaceChildren(new Option('Direct Q (no parent routine)',''),...data.routines.map(ref=>new Option(ref,ref)));
      if(data.active&&!data.routines.includes(data.active))routine.append(new Option(data.active+' (missing)',data.active));
      routine.value=data.active;routineSave.disabled=false;
      routineNote.textContent='The parent routine must end with the selected chat Q command.';
    }catch(error){capture(error,'SITE projector');routineNote.textContent=error.message;}}
    routineSave.onclick=async()=>{routineSave.disabled=true;try{
      await request('routine_selection',routine.value);routineNote.textContent='Selected for the next message.';
    }catch(error){capture(error,'SITE projector');routineNote.textContent=error.message;}finally{routineSave.disabled=false;}};
    readRoutine();
    const box=document.createElement('details'),title=document.createElement('summary'),note=document.createElement('p'),save=document.createElement('button');
    box.className='wg-settings-section';box.open=true;title.textContent='Chat streams';box.append(title);
    const fields={};
    for(const [key,label,choices] of [['response','Chat answer',['live','after']],['thinking','Thinking',['live','after','hidden']],['qc','QC routine debug',['live','after','hidden']]]){
      const control=document.createElement('select'),line=document.createElement('label');
      control.className='wg-select';control.append(...choices.map(value=>new Option({live:'Live',after:'After completion',hidden:'Hidden'}[value],value)));
      line.className='wg-field';line.textContent=label;line.append(control);box.append(line);fields[key]=control;
    }
    for(const [key,label] of [['thinking_auto_close','Close thinking automatically'],['qc_auto_close','Close QC debug automatically']]){
      const control=document.createElement('input'),line=document.createElement('label');control.type='checkbox';
      line.append(control,document.createTextNode(label));box.append(line);fields[key]=control;
    }
    save.className='wg-button';save.textContent='Apply chat stream settings';save.disabled=true;note.setAttribute('role','status');box.append(save,note);settings.append(box);
    async function readStreams(){try{const data=await request('stream_settings');for(const [key,control] of Object.entries(fields)){
      if(control.type==='checkbox')control.checked=data[key]===true;else control.value=data[key];}save.disabled=false;
      }catch(error){capture(error,'SITE projector');note.textContent=error.message;}}
    save.onclick=async()=>{save.disabled=true;try{
      await request('stream_settings',Object.fromEntries(Object.entries(fields).map(([key,control])=>[key,control.type==='checkbox'?control.checked:control.value])));
      note.textContent='Saved for this chat.';document.dispatchEvent(new Event('aigmos-chat-admitted'));
    }catch(error){capture(error,'SITE projector');note.textContent=error.message;}finally{save.disabled=false;}};
    readStreams();
  }
  if(spec.model_selector){
    const box=document.createElement('details'), summary=document.createElement('summary');
    const panel=document.createElement('div'), list=document.createElement('div'), search=document.createElement('input');
    const provider=document.createElement('select'), providerLabel=document.createElement('label'), note=document.createElement('p');
    const options=document.createElement('details'), optionsTitle=document.createElement('summary');
    const ctx=document.createElement('input'), budget=document.createElement('input'), apply=document.createElement('button');
    const ctxLabel=document.createElement('label'), budgetLabel=document.createElement('label'), optionNote=document.createElement('p');
    const sampling={},flags={};
    for(const [key,title] of (spec.stream_settings?[['stream','Native stream transport'],['think','Model thinking']]:[['stream','Stream response'],['think','Thinking'],['view_thinking','Show thinking stream']])){
      const label=document.createElement('label'),input=document.createElement('input');
      input.type='checkbox';label.append(input,document.createTextNode(title));flags[key]={input,label};
    }
    function syncFlags(){
      const show=flags.view_thinking?.input;
      if(!show)return;
      show.disabled=working||!flags.stream.input.checked||!flags.think.input.checked;
      if(!flags.stream.input.checked||!flags.think.input.checked)show.checked=false;
    }
    flags.stream.input.onchange=flags.think.input.onchange=syncFlags;
    for(const [key,min,max] of [['temperature',0,2],['top_p',0,1],['presence_penalty',-2,2]]){
      const label=document.createElement('label'),input=document.createElement('input');label.textContent=key;
      input.type='number';input.min=min;input.max=max;input.step='0.05';input.className='wg-input';input.placeholder='Provider default';
      label.append(input);sampling[key]={input,label};
    }
    box.className='wg-picker'; summary.className='wg-picker-trigger'; summary.textContent='Select model';
    panel.className='wg-picker-panel wg-stack'; list.className='wg-choice-list';
    search.className='wg-input'; search.type='search'; search.placeholder='Search installed models'; search.setAttribute('aria-label','Search installed models');
    provider.className='wg-select'; providerLabel.className='wg-field';providerLabel.textContent='Provider';providerLabel.append(provider);
    note.className='wg-status';note.setAttribute('role','status');optionNote.className='wg-status';optionNote.setAttribute('role','status');
    list.setAttribute('aria-label','Installed models');
    panel.append(providerLabel,search,list,note);box.append(summary,panel);toolbar.prepend(box);
    optionsTitle.textContent='Model parameters';options.className='wg-settings-section';options.open=true;
    ctx.type='number';ctx.min=1;ctx.max=16777216;ctx.className='wg-input';ctxLabel.className='wg-field';ctxLabel.textContent='Context capacity';ctxLabel.append(ctx);
    budget.type='number';budget.min=1;budget.max=1048576;budget.className='wg-input';budgetLabel.className='wg-field';budgetLabel.textContent='Output token limit';budgetLabel.append(budget);
    apply.className='wg-button';apply.textContent='Apply parameters';apply.disabled=true;
    options.append(optionsTitle,ctxLabel,budgetLabel,...Object.values(sampling).map(row=>row.label),...Object.values(flags).map(row=>row.label),apply,optionNote);settings.prepend(options);settings.prepend(settingsTitle);
    let selected=null, rows=[], working=false;
    function setWorking(value){
      working=value;provider.disabled=value;search.disabled=value;ctx.disabled=value;budget.disabled=value;
      for(const row of Object.values(flags))row.input.disabled=value;
      syncFlags();apply.disabled=value||!selected;render();
    }
    function render(){
      const term=search.value.trim().toLowerCase();
      const matches=rows.filter(row=>[row.name,row.family,row.parameter_size,row.quantization].filter(Boolean).join(' ').toLowerCase().includes(term));
      list.replaceChildren();
      for(const row of matches){
        const button=document.createElement('button'), title=document.createElement('strong'), meta=document.createElement('small');
        button.type='button';button.className='wg-choice';button.disabled=working;
        button.setAttribute('aria-pressed',String(selected?.provider===provider.value&&selected?.model===row.name));
        title.textContent=row.name;
        meta.textContent=[row.parameter_size,row.quantization,Number.isFinite(row.size_bytes)?(row.size_bytes/1073741824).toFixed(2)+' GiB':''].filter(Boolean).join(' / ');
        button.append(title);if(meta.textContent)button.append(meta);
        button.onclick=()=>selectModel(provider.value,row.name,selected.capacity,selected.max_tokens,note,true);
        list.append(button);
      }
      if(!matches.length&&!working){const empty=document.createElement('small');empty.textContent=rows.length?'No matching models':'No installed models';list.append(empty);}
    }
    function showSelected(data){
      selected=data;summary.textContent=data.model+' / '+data.provider;
      ctx.value=data.capacity;budget.value=data.max_tokens;
      for(const [key,row] of Object.entries(sampling))row.input.value=key==='presence_penalty'?(data.presence_penalty??0):(data.sampling?.[key]??'');
      for(const [key,row] of Object.entries(flags))row.input.checked=data[key]===true;
      syncFlags();
    }
    async function readModels(){
      if(working)return;
      setWorking(true);note.textContent='Reading installed models...';
      try{
        const data=await request('model');
        showSelected(data);provider.replaceChildren(...data.providers.map(alias=>new Option(alias,alias)));
        provider.value=data.provider;rows=data.catalog;
        note.textContent=data.inventory_available?(rows.some(row=>row.name===data.model)?'':'Active model not installed'):'Provider inventory unavailable';
      }catch(error){capture(error,'SITE projector');rows=[];note.textContent=error.message;}
      finally{setWorking(false);}
    }
    box.ontoggle=()=>{if(box.open)readModels();};
    search.oninput=render;
    provider.onchange=async()=>{
      if(working)return;
      rows=[];setWorking(true);note.textContent='Reading installed models...';
      try{rows=await request('catalog-'+provider.value);note.textContent='';}
      catch(error){capture(error,'SITE projector');note.textContent=error.message;}
      finally{setWorking(false);}
    };
    async function selectModel(alias,model,capacity,max,message,close){
      if(working||busy||modelChanging||!selected)return;
      if(!alias||!model||!Number.isInteger(capacity)||!Number.isInteger(max)||
         capacity<1||capacity>16777216||max<1||max>1048576||max>capacity){
        message.textContent='Invalid context or output limit';return;
      }
      modelChanging=true;send.disabled=true;setWorking(true);
      try{
        const params={};
        for(const [key,row] of Object.entries(sampling)){
          if(row.input.value==='')continue;
          const val=Number(row.input.value);
          if(!Number.isFinite(val)||val<Number(row.input.min)||val>Number(row.input.max))throw Error('Invalid '+key);
          params[key]=val;
        }
        const streamFlags=Object.fromEntries(Object.entries(flags).map(([key,row])=>[key,row.input.checked]));
        if(spec.stream_settings)streamFlags.view_thinking=false;
        await request('model_select',{provider:alias,model,num_ctx:capacity,max_tokens:max,...params,...streamFlags});
        showSelected({...selected,...streamFlags,provider:alias,model,capacity,max_tokens:max,sampling:params,presence_penalty:params.presence_penalty??0});
        meter.hidden=true;context.textContent='Context: unknown';
        message.textContent='Selected for next turn; history retained.';
        if(close)box.open=false;
      }catch(error){capture(error,'SITE projector');message.textContent=error.message;}
      finally{modelChanging=false;setWorking(false);await refresh();}
    }
    apply.onclick=()=>{if(selected)selectModel(selected.provider,selected.model,Number(ctx.value),Number(budget.value),optionNote,false);};
    readModels();
  }
  async function refresh(){
    const dialog=slot.closest('dialog');
    if(loading||busy||(dialog&&!dialog.open))return;
    loading=true;
    try{
      const state=await request('status'), rows=settingsOnly?{}:await request('history'), info=await request('context');
      const usage=info.measurement;
      meter.hidden=!usage;
      if(usage){
        meter.max=usage.capacity; meter.value=usage.used;
        context.textContent=usage.model+' | Context: '+usage.used+'/'+usage.capacity+' tokens ('+
          (100*usage.used/usage.capacity).toFixed(1)+'%), '+usage.remaining+' remaining'+
          (info.stale?' | previous turn':' | last inference');
      }else{
        context.textContent=(info.model?info.model+' | ':'')+'Context: unknown'+
          (info.capacity?' / configured '+info.capacity:'');
      }
      const serial=JSON.stringify(rows);
      if(serial!==last){
        history.replaceChildren();
        for(const key of Object.keys(rows).sort((a,b)=>Number(a)-Number(b))){
          for(const [name,value] of [['You',rows[key].prompt],[spec.role,rows[key].response]]){
            const entry=document.createElement('div'), title=document.createElement('strong'), body=document.createElement('p');
            entry.className='wg-message';entry.dataset.speaker=name==='You'?'user':'assistant';
            title.textContent=name; body.textContent=value; entry.append(title,body); history.append(entry);
          }
        }
        last=serial;history.scrollTop=history.scrollHeight;
      }
      status.textContent=state;
      send.disabled=(!spec.instance_selection&&state==='pending')||modelChanging;
    }catch(error){capture(error,'SITE projector');status.textContent=error.message; send.disabled=true;}
    finally{loading=false;}
  }
  send.onclick=async()=>{
    if(busy||modelChanging||!input.value.trim())return;
    busy=true; send.disabled=true; status.textContent='Sending...';
    try{await request('send',input.value); input.value='';}
    catch(error){capture(error,'SITE projector');status.textContent=error.message;}
    finally{busy=false;await refresh();}
  };
  input.onkeydown=event=>{if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)){event.preventDefault();if(!send.disabled)send.click();}};
  refresh();setInterval(refresh,1000);return true;
}
"""


def project_rest_panels(specs, read_admitted, action_admitted):
    """Project declarative REST list panels, with no business operations.
 
    The caller supplies admission from the selected EXP and event bindings.
    This is SITE geometry/binding projection, not REST dispatch.
    """
    import re
    field = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*\Z")
    projectors = {}
    for page, panels in specs.items():
        projectors[page] = {}
        for kind, panel, attrs in panels:
            if kind != "rest_list":
                raise ValueError("Unselected canonical REST panel: " + kind)
            actions = {key[7:]: value for key, value in attrs.items() if key.startswith("action.")}
            if (set(attrs) - {"read", "key", "columns"} - {"action." + label for label in actions}
                    or not {"read", "key", "columns"}.issubset(attrs)
                    or not field.fullmatch(attrs["key"]) or not read_admitted(attrs["read"])
                    or len(actions) > 8
                    or any(not 1 <= len(label) <= 32 or not action_admitted(route)
                           for label, route in actions.items())):
                raise ValueError("Unadmitted REST list binding")
            columns = []
            for entry in attrs["columns"].split(","):
                key, sep, label = entry.partition(":")
                if not sep or not field.fullmatch(key) or not 1 <= len(label) <= 40:
                    raise ValueError("Invalid REST list column")
                columns.append({"key": key, "label": label})
            if not 1 <= len(columns) <= 12 or len({row["key"] for row in columns}) != len(columns):
                raise ValueError("Invalid REST list columns")
            projectors[page][panel] = {"kind": "rest_list", "read": attrs["read"],
                "key": attrs["key"], "columns": columns, "actions": actions}
    return projectors


def site_assets(site, *, projectors=None, package_style=None, diagnostics=False):
    """Serialize a trusted public projection; not raw templates or STATE."""
    if type(site) is not dict or set(site) != {"tree", "layouts"}:
        raise ValueError("Invalid public SITE projection")
    tree, layouts = site["tree"], site["layouts"]
    if tree is None or type(layouts) is not dict:
        raise ValueError("No published SITE pages")
    paths = set()

    def visit(node):
        path = node["path"]
        if (path in paths or path == "/lib" or path == "/style" or
                path.startswith(("/lib/", "/style/", "/rest/")) or path == "/rest"):
            raise ValueError("Reserved or duplicate SITE route")
        paths.add(path)
        for child in node["children"]:
            visit(child)

    visit(tree)
    if set(layouts) != paths or "/" not in paths:
        raise ValueError("Incomplete public SITE projection")
    # JSON string literal passed to JSON.parse avoids JS object-literal
    # semantics. It is an external module, never interpolated into HTML.
    payload = json.dumps(dict(site, projectors=projectors or {}), ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    data = ("export default JSON.parse(" + json.dumps(payload) + ");\n").encode("ascii")
    shell = _SITE_INDEX
    if diagnostics is True:
        shell = shell.replace(b'src="/lib/webengine/diagnostics.js"',
                              b'src="/lib/webengine/diagnostics.js" data-backend-errors="true"', 1)
    style_assets = {}
    if package_style is not None:
        module, css = package_style
        if (type(module) is not str or not 1 <= len(module) <= 64
                or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in module)
                or type(css) is not bytes or len(css) > 65536):
            raise ValueError("Invalid selected package style")
        route = "/module-style/" + module + ".css"
        if route in paths:
            raise ValueError("Conflicting package style URL")
        link = ('<link rel="stylesheet" href="' + route + '">').encode("ascii")
        shell = shell.replace(b"</head>", link + b"</head>", 1)
        style_assets[route] = (_CSS, css)
    assets = {path: (_HTML, shell) for path in paths}
    assets.update(style_assets)
    assets["/lib/webengine/site-data.js"] = (_JS, data)
    assets["/lib/webengine/site-front.js"] = (_JS, _SITE_FRONT)
    assets["/lib/webengine/site-projectors.js"] = (_JS, _SITE_PROJECTORS)
    return validate_public_assets(assets)


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _reply(self, status, mime, body):
        self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "connect-src 'self'; object-src 'none'; frame-ancestors 'none'; "
                         "base-uri 'none'; form-action 'none'")
        self.send_header("Connection", "close")
        self.end_headers()
        if getattr(self, "command", None) != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        self._reply(code, "text/plain; charset=utf-8", b"Request rejected")

    def _read(self):
        # This is public HTTP, never an authenticated or CS transport.
        if (self.headers.get_all("Authorization") or
                self.headers.get_all("Transfer-Encoding") or
                self.headers.get_all("Content-Length")):
            return self.send_error(400)
        request = self.requestline.split()
        if len(request) != 3 or request[1] != self.path:
            return self.send_error(400)
        asset = self.server.assets.get(self.path)
        if asset is None:
            return self.send_error(404)
        self._reply(200, *asset)

    do_GET = _read
    do_HEAD = _read

    def do_POST(self):
        self.send_error(405)


class WebEngineBinding(PublicHTTPBinding):
    """One public WebEngine endpoint. Does not start until Expose starts it."""
    def __init__(self, source_root, bind_ip, port, errors, selected_pages=None,
                 site_provider=None):
        if (type(bind_ip) is not str or ipaddress.ip_address(bind_ip).version != 4
                or type(port) is not int or not 1 <= port <= 65535):
            raise ValueError("Invalid WebEngine endpoint")
        self._source, self._bind, self._port = source_root, bind_ip, port
        self._errors = errors
        self._pages = None if selected_pages is None else validate_public_assets(selected_pages)
        if site_provider is not None and not callable(site_provider):
            raise ValueError("Invalid public SITE provider")
        self._site_provider = site_provider
        self._server = self._thread = None

    def declared_endpoint(self):
        return {"bind_ip": self._bind, "port": self._port, "transport": "tcp",
                "scheme": "http", "service": "webengine", "authenticated": False}

    def start(self):
        if self._server is not None:
            self._errors.fail("WEBENGINE_LIFECYCLE", "WebEngine already active", "EXPOSE")
        try:
            site = self._site_provider() if self._site_provider is not None else None
            assets = public_assets(self._source, self._pages, site)
        except (OSError, ValueError):
            self._errors.fail("WEBENGINE_ASSETS", "Selected public WebEngine assets unavailable", "EXPOSE")
        try:
            server = PublicHTTPServer((self._bind, self._port), _Handler)
        except OSError as error:
            detail = (f" (errno {error.errno}: {os.strerror(error.errno)})"
                      if type(error.errno) is int else "")
            self._errors.fail("WEBENGINE_BIND",
                              f"WebEngine HTTP bind failed at {self._bind}:{self._port}" + detail,
                              "EXPOSE")
        server.assets = assets
        self._start_public(server, "webengine")
