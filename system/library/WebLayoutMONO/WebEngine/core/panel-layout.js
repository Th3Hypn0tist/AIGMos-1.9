// Presentation-only projection of the validated AIGMos .tmpl tree.
const MAX_NODES = 1024; // Includes implicit cells introduced by normalization.
const MAX_DEPTH = 64;
const MAX_PANELS = 128;

function normalizePanelLayout(layout, placements) {
  let count = 0;
  let textLength = 0;
  const ids = [];
  function visit(node, allowed, depth) {
    if (++count > MAX_NODES || depth > MAX_DEPTH ||
        !node || typeof node !== 'object' || Array.isArray(node) ||
        !allowed.includes(node.type)) {
      throw new Error('invalid #WEB panel layout node');
    }
    const type = node.type;
    const field = type === 'row' ? 'cells' : 'children';
    const size = type === 'row' ? 'h' : type === 'cell' ? 'w' : null;
    const keys = ['type', ...(type === 'panel' ? ['id'] :
      type === 'text' ? ['value'] : [field, ...(size ? [size] : [])])];
    if (Object.keys(node).some(key => !keys.includes(key))) {
      throw new Error('unknown #WEB panel layout field');
    }
    const result = { type };
    if (type === 'panel') {
      if (typeof node.id !== 'string' || !/^[A-Za-z_][A-Za-z0-9_.-]*$/.test(node.id) ||
          ids.length >= MAX_PANELS || ids.includes(node.id)) {
        throw new Error('invalid #WEB panel layout identity');
      }
      ids.push(node.id);
      result.id = node.id;
    } else if (type === 'text') {
      if (typeof node.value !== 'string' || !node.value ||
          (textLength += node.value.length) > 65536) {
        throw new Error('invalid #WEB panel layout text');
      }
      result.value = node.value;
    } else {
      if (size && Object.hasOwn(node, size)) {
        if (!Number.isInteger(node[size]) || node[size] < 0 || node[size] > 100) {
          throw new Error('invalid #WEB panel layout percentage');
        }
        result[size] = node[size];
      }
      if (!Array.isArray(node[field]) || !node[field].length ||
          node[field].length > MAX_NODES) {
        throw new Error('invalid #WEB panel layout children');
      }
      const next = type === 'layout' ? ['row'] : type === 'row' ? ['cell'] :
        ['row', 'panel', 'text'];
      result[field] = Object.freeze(node[field].map(child => visit(child, next, depth + 1)));
    }
    return Object.freeze(result);
  }
  const normalized = visit(layout, ['layout'], 0);
  if (!ids.length || ids.length !== placements.length ||
      ids.some((id, i) => id !== placements[i].id)) {
    throw new Error('#WEB panel layout must match ordered projector placements');
  }
  return normalized;
}

// Explicit percentages consume their share; unspecified siblings divide the
// remainder. Overbooked percentages scale down. Browser minimum content size
// and scrolling can differ from terminal cell allocation.
function weights(nodes, key) {
  const total = nodes.reduce((sum, node) => sum + (node[key] ?? 0), 0);
  const automatic = nodes.filter(node => !Object.hasOwn(node, key)).length;
  return nodes.map((node, i) => {
    if (!Object.hasOwn(node, key)) return Math.max(0, 100 - total) / automatic;
    return node[key] + (!automatic && i === nodes.length - 1 ? Math.max(0, 100 - total) : 0);
  });
}

function mountPanelLayout(document, parent, layout) {
  const slots = new Map();
  function render(node, target, weight) {
    const element = document.createElement('div');
    element.className = 'we-layout-' + node.type;
    if (weight !== undefined) element.style.flex = weight + ' 1 0%';
    if (node.type === 'panel') slots.set(node.id, element);
    else if (node.type === 'text') element.textContent = node.value;
    else {
      const children = node.type === 'row' ? node.cells : node.children;
      const shares = weights(children, node.type === 'row' ? 'w' : 'h');
      children.forEach((child, i) => render(child, element, shares[i]));
    }
    target.append(element);
  }
  render(layout, parent);
  return slots;
}

export { normalizePanelLayout, mountPanelLayout };
