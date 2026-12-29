// Concept-free DOM construction and structural composition.

const flat = values => values.flat(Infinity).filter(value => value != null && value !== false);

function requireDocument(document) {
  if (!document || typeof document.createElement !== 'function' || typeof document.createTextNode !== 'function') {
    throw new Error('WebGUI requires a DOM-compatible document');
  }
  return document;
}

function isNode(value) {
  return value != null && typeof value === 'object' && Number.isInteger(value.nodeType);
}

function child(document, value) {
  return isNode(value) ? value : document.createTextNode(String(value));
}

class DOMStructure {
  constructor({ document = globalThis.document } = {}) {
    this.document = requireDocument(document);
    this.listeners = [];
  }

  h(tag, props = {}, children = []) {
    const node = this.document.createElement(tag);
    for (const [key, value] of Object.entries(props)) {
      if (value == null) continue;
      if (key === 'innerHTML') throw new Error('WebGUI does not accept innerHTML; compose nodes or use text');
      if (key === 'className') node.className = value;
      else if (key === 'text') node.textContent = value;
      else if (key === 'dataset') Object.assign(node.dataset, value);
      else if (key === 'style') Object.assign(node.style, value);
      else if (key === 'on') {
        for (const [event, handler] of Object.entries(value)) {
          if (typeof handler !== 'function') throw new Error(`WebGUI event handler ${event} must be a function`);
          node.addEventListener(event, handler);
          this.listeners.push(() => node.removeEventListener(event, handler));
        }
      } else if (key === 'attrs') {
        for (const [name, attribute] of Object.entries(value)) node.setAttribute(name, attribute);
      } else if (key in node) node[key] = value;
      else node.setAttribute(key, value);
    }
    node.append(...flat([children]).map(value => child(this.document, value)));
    return node;
  }

  button(text, props = {}, children = []) {
    return this.h('button', { type: 'button', ...props, dataset: { ui: 'button', ...(props.dataset ?? {}) } }, children.length ? children : text);
  }
  input(props = {}) { return this.h('input', { ...props, dataset: { ui: 'input', ...(props.dataset ?? {}) } }); }
  select(props = {}, children = []) { return this.h('select', { ...props, dataset: { ui: 'select', ...(props.dataset ?? {}) } }, children); }
  option(value, text, props = {}) { return this.h('option', { ...props, value, text }); }
  textarea(props = {}) { return this.h('textarea', { ...props, dataset: { ui: 'textarea', ...(props.dataset ?? {}) } }); }
  field(text, control, props = {}) { return this.h('label', { ...props, dataset: { ui: 'field', ...(props.dataset ?? {}) } }, [text, control]); }
  row(children, props = {}) { return this.h('div', { ...props, dataset: { ui: 'row', ...(props.dataset ?? {}) } }, children); }
  stack(children, props = {}) { return this.h('div', { ...props, dataset: { ui: 'stack', ...(props.dataset ?? {}) } }, children); }
  dialog({ id, title, children = [], dataset = {}, className = '' } = {}) {
    const close = this.button('Close', { className: 'wg-button' });
    const header = this.h('header', { className: 'wg-dialog-header' }, [this.h('h3', { text: title ?? '' }), close]);
    const body = this.h('div', { className: 'wg-dialog-content' }, children);
    const card = this.h('div', { className, dataset: { ui: 'dialog-card' }, attrs: { role: 'document' } }, [header, body]);
    const node = this.h('dialog', { id, className: 'wg-dialog', dataset: { ui: 'dialog', ...dataset }, attrs: { 'aria-label': title || 'Dialog' } }, [card]);
    close.onclick = () => this.hide(node);
    return node;
  }
  bindPopup(trigger, { host, title, mount, onOpen, onError } = {}) {
    let dialog = null;
    const open = () => {
      if (!dialog) {
        const content = this.h('div');
        const candidate = this.dialog({ title, children: [content] });
        host.append(candidate);
        try { mount(content); dialog = candidate; }
        catch (error) { candidate.remove(); trigger.title = error.message; onError?.(error); return; }
      }
      this.show(dialog);
      onOpen?.();
    };
    trigger.addEventListener('click', open);
    this.listeners.push(() => trigger.removeEventListener('click', open));
    return { open, get dialog() { return dialog; } };
  }
  // Generic diagnostics projection. The host supplies the report and collection policy.
  diagnosticsPanel({host, snapshot, refresh, count, subscribe, onError, filename = 'errors.json'} = {}) {
    const trigger = this.button('Errors', {className: 'wg-button wg-diagnostic-button'});
    host.append(trigger);
    let output, status, refreshButton, popup, busy = false;
    const render = () => {
      const n = count();
      trigger.textContent = n ? 'Errors (' + n + ')' : 'Errors';
      trigger.dataset.hasErrors = String(n > 0);
      if (output && popup?.dialog?.open) output.textContent = JSON.stringify(snapshot(), null, 2);
    };
    const load = async () => {
      if (busy) return;
      busy = true;
      refreshButton.disabled = true;
      status.textContent = 'Loading diagnostics...';
      try { await refresh(); status.textContent = ''; }
      catch (error) { onError?.(error); status.textContent = 'Diagnostics unavailable'; }
      finally { busy = false; refreshButton.disabled = false; render(); }
    };
    popup = this.bindPopup(trigger, {
      host, title: 'Errors', onError, onOpen: load,
      mount: content => {
        const toolbar = this.h('div', {className: 'wg-diagnostic-toolbar'});
        refreshButton = this.button('Refresh', {className: 'wg-button'});
        const copy = this.button('Copy report', {className: 'wg-button'});
        const download = this.button('Save JSON', {className: 'wg-button'});
        const view = this.document.defaultView;
        const text = () => JSON.stringify(snapshot(), null, 2);
        copy.onclick = async () => {
          const report = text();
          try {
            if (view?.navigator?.clipboard?.writeText) {
              await view.navigator.clipboard.writeText(report);
              status.textContent = 'Copied';
              return;
            }
            // HTTP LAN has no secure-context Clipboard API. Select the
            // displayed report and use the browser's user-initiated copy.
            output.textContent = report;
            const selection = view.getSelection();
            const range = this.document.createRange();
            range.selectNodeContents(output);
            selection.removeAllRanges();
            selection.addRange(range);
            if (this.document.execCommand('copy')) {
              selection.removeAllRanges();
              status.textContent = 'Copied';
            } else {
              status.textContent = 'Report selected. Press Ctrl+C (Cmd+C on Mac).';
            }
          } catch (error) {
            onError?.(error);
            status.textContent = 'Copy failed. Select the report manually or use Save JSON.';
          }
        };
        download.onclick = () => {
          let url;
          try {
            url = view.URL.createObjectURL(new view.Blob([text()], {type: 'application/json'}));
            const anchor = this.h('a', {attrs: {href: url, download: filename}});
            content.append(anchor); anchor.click(); anchor.remove();
            status.textContent = 'Report saved';
          } catch (error) { onError?.(error); status.textContent = 'Save failed'; }
          finally { if (url) view.setTimeout(() => view.URL.revokeObjectURL(url), 1000); }
        };
        refreshButton.onclick = load;
        status = this.h('p', {attrs: {role: 'status'}});
        output = this.h('pre', {className: 'wg-diagnostic-report', text: text()});
        toolbar.append(refreshButton, copy, download);
        content.append(toolbar, status, output);
      }
    });
    this.listeners.push(subscribe(render));
    render();
    return popup;
  }
  // Generic navigation of a detached inventory; IDs remain opaque to WebGUI.
  arrayEditor({ onChange, format = value => String(value), parse = value => value, empty = () => '', renderExtra = null } = {}) {
    const root = this.h('div', { className: 'wg-array-editor' });
    const rows = this.h('div', { className: 'wg-array-rows' });
    const add = this.button('Add item', { className: 'wg-button' });
    root.append(rows, add);
    let values = [], disabled = true, readOnly = false;
    const change = () => onChange?.();
    const render = () => {
      rows.replaceChildren();
      values.forEach((value, index) => {
        const input = this.h('input', { className: 'wg-input', value: format(value), disabled, readOnly, attrs: { 'aria-label': 'Item ' + index } });
        const remove = this.button('Delete', { className: 'wg-button', disabled: disabled || readOnly, hidden: readOnly });
        const row = this.h('div', { className: 'wg-array-row' }, [this.h('span', { text: String(index) }), input, remove]);
        const extra = renderExtra ? this.h('div', { className: 'wg-array-extra' }) : null;
        const decorate = () => {
          if (!extra) return;
          const child = renderExtra(values[index], index);
          extra.replaceChildren(...(child ? [child] : [])); extra.hidden = !child;
        };
        if (extra) { row.append(extra); decorate(); }
        input.oninput = () => { values[index] = parse(input.value); decorate(); change(); };
        remove.onclick = () => { if (!disabled && !readOnly) { values.splice(index, 1); render(); change(); } };
        rows.append(row);
      });
      add.disabled = disabled || readOnly;
      add.hidden = readOnly;
    };
    add.onclick = () => { if (!disabled && !readOnly) { values.push(empty()); render(); change(); } };
    render();
    return { root, set(value) { if (!Array.isArray(value)) throw Error('Ordered array required'); values = value.slice(); render(); },
      value() { return values.slice(); },
      setState(nextDisabled, nextReadOnly) { if (nextDisabled === disabled && nextReadOnly === readOnly) return; disabled = nextDisabled; readOnly = nextReadOnly; render(); } };
  }
  findReplace(trigger, {host, read, write, writable, onError,
    search = (parts, query) => {
      const matches = [];
      let count = 0;
      parts.forEach((value, index) => {
        for (let at = value.indexOf(query); at !== -1; at = value.indexOf(query, at + query.length)) {
          count++;
          if (matches.length < 80) matches.push({index, start:at,
            preview:value.slice(Math.max(0,at-35),Math.min(value.length,at+query.length+35))});
        }
      });
      return {count, matches};
    },
    replace = (parts, query, replacement) => parts.map(value => value.split(query).join(replacement))
  } = {}) {
    let query, replacement, summary, matches, apply, replaceRow;
    const run = fn => {try {fn();} catch (error) {summary.textContent=error.message;onError?.(error);}};
    const evaluate = () => {
      matches.replaceChildren();
      const canWrite = !!write && writable();
      replaceRow.hidden = !canWrite;apply.hidden = !canWrite;
      apply.disabled = !canWrite || !query.value;
      if (!query.value) {summary.textContent='';return;}
      const found = search(read(), query.value);
      summary.textContent = found.count + ' matches' + (found.count>found.matches.length?' (first '+found.matches.length+' shown)':'');
      for(const row of found.matches){
        const item=this.h('li',{text:row.preview,attrs:{title:'Item '+row.index+', offset '+row.start}});
        matches.append(item);
      }
    };
    return this.bindPopup(trigger,{host,title:'Find / Replace',onError,
      onOpen:()=>run(evaluate),mount:content=>{
        query=this.h('input',{className:'wg-input',attrs:{'aria-label':'Find text',placeholder:'Find text',maxlength:'512'}});
        replacement=this.h('input',{className:'wg-input',attrs:{'aria-label':'Replacement text',placeholder:'Replacement text'}});
        replaceRow=this.h('div',{className:'wg-field'},[replacement]);
        apply=this.button('Replace all in draft',{className:'wg-button'});
        summary=this.h('p',{attrs:{role:'status'}});
        matches=this.h('ul',{className:'wg-find-results'});
        query.oninput=()=>run(evaluate);
        apply.onclick=()=>run(()=>{
          if(!query.value||!write||!writable())return;
          const before=read(), after=replace(before,query.value,replacement.value);
          if(!Array.isArray(after)||after.length!==before.length||after.some(part=>typeof part!=='string'))
            throw Error('Replacement must preserve the projected items');
          if(after.some((part,index)=>part!==before[index]))write(after);
          evaluate();
        });
        content.append(query,replaceRow,apply,summary,matches);
      }});
  }
  collectionNavigator({ title, onSelect, onNew, onFolder,
    search = (items, query) => items.filter(item => item.id.toLowerCase().includes(query.toLowerCase())) } = {}) {
    const d = this.document;
    const root = this.h('div', { className: 'wg-collection' });
    const tree = this.h('nav', { className: 'wg-collection-tree', attrs: { 'aria-label': title || 'Items' } });
    const right = this.h('div', { className: 'wg-collection-right' });
    const crumbs = this.h('nav', { className: 'wg-collection-crumbs', attrs: { 'aria-label': 'Location' } });
    const contents = this.h('div', { className: 'wg-collection-contents' });
    const content = this.h('div', { className: 'wg-collection-editor' });
    const searchBox = this.h('input',{className:'wg-input',attrs:{'aria-label':'Search items',placeholder:'Search items',type:'search'}});
    const treeItems = this.h('div',{className:'wg-collection-tree-items'});
    tree.append(searchBox,treeItems);
    root.append(tree, right); right.append(crumbs, contents, content);
    let items = [], selected = null, folder = [], disabled = false;
    searchBox.oninput = () => render();
    const expanded = new Set();
    const key = path => JSON.stringify(path);
    const isPrefix = (path, full) => path.every((part, i) => full[i] === part);
    function icon(kind) {
      const svg = d.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('aria-hidden', 'true');
      svg.setAttribute('class', 'wg-collection-icon');
      const paths = kind === 'folder'
        ? ['M2.5 6h7l2 2H21v12H2.5z']
        : ['M2 12C2 4 9 4 12 12S22 20 22 12 15 4 12 12 2 20 2 12',
           'M4 12C4 7 9 7 12 12S20 17 20 12 15 7 12 12 4 17 4 12',
           'M5 8l2 2m10 4 2 2M5 16l2-2m10-4 2-2'];
      for (const data of paths) {
        const path = d.createElementNS(svg.namespaceURI, 'path');
        path.setAttribute('d', data); path.setAttribute('fill', 'none');
        path.setAttribute('stroke', 'currentColor'); path.setAttribute('stroke-width', kind === 'folder' ? '1.6' : '1.1');
        path.setAttribute('stroke-linecap', 'round'); path.setAttribute('stroke-linejoin', 'round'); svg.append(path);
      }
      return svg;
    }
    const button = (label, handler, kind, current = false) => {
      const node = this.button('', { className: 'wg-collection-item', disabled });
      if (kind) node.append(icon(kind));
      node.append(d.createTextNode(label)); node.onclick = handler;
      if (current) node.setAttribute('aria-current', 'true');
      return node;
    };
    function children(path) {
      const folders = new Map(), leaves = [];
      for (const item of items) {
        if (!isPrefix(path, item.path) || item.path.length <= path.length) continue;
        if (item.path.length === path.length + 1) leaves.push(item);
        else folders.set(item.path[path.length], [...path, item.path[path.length]]);
      }
      return [folders, leaves];
    }
    function chooseFolder(path) {
      if (onFolder?.() === false) return;
      selected = null; folder = path;
      for (let i = 1; i <= path.length; i++) expanded.add(key(path.slice(0, i)));
      render();
    }
    function chooseItem(item) {
      onSelect?.(item.id);
    }
    function itemLabel(item) { return item.label ?? item.path[item.path.length - 1]; }
    function renderTree(host, path) {
      const [folders, leaves] = children(path);
      for (const [label, child] of folders) {
        const node = d.createElement('div'); node.className = 'wg-collection-branch';
        const open = expanded.has(key(child));
        const control = button(label, () => {
          if (onFolder?.() === false) return;
          selected = null; folder = child;
          if (open) expanded.delete(key(child)); else expanded.add(key(child));
          render();
        }, 'folder', key(folder) === key(child));
        control.setAttribute('aria-expanded', String(open)); node.append(control);
        if (open) { const nested = d.createElement('div'); nested.className = 'wg-collection-nested'; renderTree(nested, child); node.append(nested); }
        host.append(node);
      }
      for (const item of leaves) host.append(button(itemLabel(item), () => chooseItem(item), 'item', item.id === selected));
    }
    function render() {
      treeItems.replaceChildren(); crumbs.replaceChildren(); contents.replaceChildren();
      searchBox.disabled=disabled;
      const query=searchBox.value.trim();
      if (onNew) treeItems.append(button('New definition', () => onNew(folder.slice())));
      if(query){
        // A custom search can only select from this already admitted collection.
        const matched = new Set(search(items.slice(),query).map(row=>row.id));
        const found=items.filter(row=>matched.has(row.id));
        for(const item of found)treeItems.append(button(item.id,()=>chooseItem(item),'item',item.id===selected));
      }else renderTree(treeItems, []);
      crumbs.append(button(title || 'Items', () => chooseFolder([]), 'folder', !folder.length));
      for (let i = 0; i < folder.length; i++) crumbs.append(button(folder[i], () => chooseFolder(folder.slice(0, i + 1)), 'folder', i === folder.length - 1));
      const [folders, leaves] = children(folder);
      // A flat inventory already fits in the left pane; do not duplicate it.
      if (!query && items.some(item => item.path.length > 1)) {
        for (const [label, path] of folders) contents.append(button(label, () => chooseFolder(path), 'folder'));
        for (const item of leaves) contents.append(button(itemLabel(item), () => chooseItem(item), 'item', item.id === selected));
      }
    }
    return {
      root, content,
      setItems(next) { items = next.slice(); if (!children(folder).some(group => group.size || group.length)) folder = []; render(); },
      select(id) {
        selected = id;
        const item = items.find(row => row.id === id);
        if (item) { folder = item.path.slice(0, -1); for (let i = 1; i <= folder.length; i++) expanded.add(key(folder.slice(0, i))); }
        render();
      },
      setDisabled(value) { if (disabled !== value) { disabled = value; render(); } }
    };
  }
  replace(parent, children = []) {
    parent.replaceChildren(...flat([children]).map(value => child(this.document, value)));
    return parent;
  }
  mount(parent, children) {
    parent.append(...flat([children]).map(value => child(this.document, value)));
    return children;
  }
  vars(node, values) {
    for (const [name, value] of Object.entries(values)) node.style.setProperty(`--${name}`, value);
    return node;
  }
  show(node) {
    if (node.localName === 'dialog') { if (!node.open) node.showModal(); }
    else node.hidden = false;
    return node;
  }
  hide(node) {
    if (node.localName === 'dialog') { if (node.open) node.close(); }
    else node.hidden = true;
    return node;
  }
  destroy() {
    for (const dispose of this.listeners.splice(0)) dispose();
  }
}

export { DOMStructure, flat };
