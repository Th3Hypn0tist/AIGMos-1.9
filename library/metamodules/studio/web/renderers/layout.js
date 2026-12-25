// Studio is a selected projector, not a second application or template parser.
import { normalizePanelLayout, mountPanelLayout } from '../../../lib/webengine/core/panel-layout.js';

const PARTS = ['tree', 'preview', 'inspector', 'status', 'help'];
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

export function mount(target, projection, context) {
  // Capabilities must be supplied by the authenticated host. No public
  // HTTP endpoint, arbitrary CS executor, local file access or fallback.
  const service = context?.studio;
  if (!service || ['edit', 'save', 'publish'].some(key => typeof service[key] !== 'function')) {
    throw new Error('Selected Studio authoring service required');
  }
  const doc = target.ownerDocument;
  const { path, editor } = projection;
  let draft = projection.draft;
  let selection = draft.selection;
  let saved = projection.saved === false ? null : draft.raw;
  let marked = null;
  let pending = false;
  let destroyed = false;
  let confirm = false;
  let message = '';
  const root = doc.createElement('div');
  root.className = 'studio-layout';
  const panes = mountPanelLayout(doc, root, normalizePanelLayout(editor.layout, editor.placements));
  const parts = new Map();
  for (const node of editor.nodes.filter(node => node.kind === 'panel')) {
    const part = node.attrs.part;
    if (node.name !== 'studio' || !PARTS.includes(part) || parts.has(part)) {
      throw new Error('Invalid Studio editor pane binding');
    }
    parts.set(part, panes.get(node.attrs.id));
  }
  if (parts.size !== PARTS.length || panes.size !== PARTS.length) {
    throw new Error('Studio requires one of each selected editor pane');
  }

  function element(tag, text, parent) {
    const el = doc.createElement(tag);
    if (text !== null) el.textContent = text;
    parent.append(el);
    return el;
  }

  function button(parent, label, handler, disabled = false) {
    const el = element('button', label, parent);
    el.type = 'button';
    el.disabled = pending || disabled;
    el.addEventListener('click', () => {
      if (!destroyed && !pending) handler();
    });
    return el;
  }

  async function perform(task) {
    if (pending || destroyed) return;
    pending = true;
    draw();
    try {
      await task();
    } catch {
      message = 'Operation rejected';
    } finally {
      pending = false;
      if (!destroyed) draw();
    }
  }

  function edit(action) {
    confirm = false;
    return perform(async () => {
      const result = await service.edit({ raw: draft.raw, action });
      if (destroyed) return;
      draft = result;
      selection = result.selection;
      message = 'Draft changed';
    });
  }

  function select(path) {
    selection = path;
    confirm = false;
    draw();
  }

  function choice(parent, values, current) {
    const el = element('select', null, parent);
    el.disabled = pending;
    for (const value of values) {
      const option = element('option', value, el);
      option.value = value;
    }
    el.value = current;
    return el;
  }

  function draw() {
    for (const pane of parts.values()) pane.replaceChildren();
    const tree = parts.get('tree');
    const preview = parts.get('preview');
    const inspector = parts.get('inspector');
    const status = parts.get('status');
    const help = parts.get('help');
    const node = draft.nodes.find(item => same(item.path, selection));
    if (!node) throw new Error('Selected layout node missing');

    element('h3', 'Template tree', tree);
    for (const item of draft.nodes) {
      const row = element('div', null, tree);
      const control = button(row, '· '.repeat(item.path.length) + item.label,
        () => select(item.path));
      control.setAttribute('aria-pressed', String(same(item.path, selection)));
    }

    element('h3', 'Preview', preview);
    const slots = mountPanelLayout(doc, preview, normalizePanelLayout(draft.layout, draft.placements));
    for (const item of draft.nodes.filter(item => item.kind === 'panel')) {
      const slot = slots.get(item.attrs.id);
      const control = button(slot, item.label, () => select(item.path));
      control.setAttribute('aria-pressed', String(same(item.path, selection)));
    }

    element('h3', node.label, inspector);
    const palette = Object.keys(draft.palette);
    const kind = choice(inspector, palette, palette[0]);
    const modes = { layout: ['row'], row: ['row', 'cell'], cell: ['row', 'cell', 'panel'],
      panel: ['panel'], text: ['panel'] };
    for (const mode of modes[node.kind] || []) {
      button(inspector, 'Add ' + mode, () =>
        edit({ op: 'insert', path: selection, mode, kind: kind.value }));
    }
    button(inspector, 'Earlier', () => edit({ op: 'reorder', path: selection, delta: -1 }), !selection.length);
    button(inspector, 'Later', () => edit({ op: 'reorder', path: selection, delta: 1 }), !selection.length);
    button(inspector, 'Delete', () => edit({ op: 'remove', path: selection }), !selection.length);
    if (node.kind === 'panel') {
      button(inspector, 'Mark panel', () => {
        marked = node.attrs.id;
        draw();
      });
    }
    if (node.kind === 'cell' && marked) {
      const source = draft.nodes.find(item => item.kind === 'panel' && item.attrs.id === marked);
      if (source) button(inspector, 'Move marked panel here', () =>
        edit({ op: 'move', path: source.path, target: selection }));
    }

    const layoutAttrs = { layout: ['id', 'title'], row: ['h'], cell: ['w'] };
    const keys = node.kind === 'panel' ? Object.keys(node.allowed) : (layoutAttrs[node.kind] || []);
    for (const key of keys) {
      const row = element('div', null, inspector);
      const label = element('label', key + ' ', row);
      const current = node.attrs[key] ?? '';
      const required = node.kind === 'panel' && Object.hasOwn(draft.palette[node.name] || {}, key);
      let input;
      if (node.kind === 'panel') {
        input = choice(label, required ? node.allowed[key] : ['', ...node.allowed[key]], current);
      } else {
        input = element('input', null, label);
        input.value = current;
        input.disabled = pending;
      }
      button(row, 'Apply', () => edit({ op: 'attribute', path: selection, key, value: input.value || null }));
    }

    element('div', path + (draft.raw === saved ? '' : ' | unsaved'), status);
    element('div', message, status).setAttribute('role', 'status');
    button(status, 'Save draft', () => {
      confirm = false;
      perform(async () => {
        await service.save(path, draft.raw);
        if (!destroyed) { saved = draft.raw; message = 'Draft saved'; }
      });
    });
    button(status, confirm ? 'Confirm publish' : 'Publish', () => {
      if (!confirm) {
        confirm = true;
        message = 'Confirm publication of this template';
        draw();
        return;
      }
      confirm = false;
      perform(async () => {
        await service.publish(path, draft.raw);
        if (!destroyed) { saved = draft.raw; message = 'Published'; }
      });
    });
    element('div', 'Select a row, cell or panel; edit its placement or parameters.', help);
    if (marked) element('div', 'Marked: #' + marked, help);
  }

  draw();
  target.replaceChildren(root);
  return { state: 'ready', destroy() {
    destroyed = true;
    target.replaceChildren();
  } };
}
