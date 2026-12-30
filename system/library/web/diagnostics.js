// WebEngine host diagnostics: one page-local collection, no global mutation,
// no browser-to-backend writes. Loaded before the managed application modules.
const records = [], subscribers = new Set(), seen = new WeakSet();
const limit = 200;
let omitted = 0;
const script = document.querySelector('script[src="/lib/webengine/diagnostics.js"]');
const backendEnabled = script?.dataset.backendErrors === 'true';
let backend = { status: backendEnabled ? 'not loaded' : 'not exposed' };

function safeLocation(value) {
  try {
    const url = new URL(value, location.href);
    return url.origin === location.origin ? url.pathname : url.protocol + '//[external]';
  } catch { return ''; }
}
function clean(value, max = 4096) {
  return String(value ?? '').replace(/https?:\/\/[^\s)]+/g, match => safeLocation(match)).slice(0, max);
}
function notify() {
  for (const listener of subscribers) listener();
}
export function capture(error, source = 'JavaScript', details = {}) {
  const object = error !== null && typeof error === 'object';
  if (object && seen.has(error)) return;
  if (object) seen.add(error);
  const row = {
    timestamp: new Date().toISOString(), source: clean(source, 128),
    message: clean(object ? error.message ?? 'Non-Error rejection' : error),
    ...details
  };
  if (object && typeof error.stack === 'string') row.stack = clean(error.stack, 8192);
  const last = records[records.length - 1];
  if (last && last.source === row.source && last.message === row.message &&
      last.stack === row.stack && last.location === row.location && last.status === row.status &&
      last.line === row.line && last.column === row.column) {
    last.repeats = (last.repeats ?? 1) + 1;
    last.lastSeen = row.timestamp;
  } else {
    records.push(row);
    if (records.length > limit) { records.shift(); omitted++; }
  }
  notify();
}
window.addEventListener('error', event => {
  if (typeof event.message === 'string') {
    capture(event.error ?? event.message, 'JavaScript', {
      location: safeLocation(event.filename), line: event.lineno, column: event.colno
    });
  } else {
    const target = event.target;
    const url = target?.src || target?.href;
    if (url) capture('Resource load failed', 'Resource', { location: safeLocation(url) });
  }
}, true);
window.addEventListener('unhandledrejection', event => capture(event.reason, 'Unhandled promise'));
document.addEventListener('securitypolicyviolation', event =>
  capture('Blocked by content security policy: ' + event.violatedDirective, 'Browser security',
          {location: safeLocation(event.blockedURI)}));

// All managed REST clients share this reporting boundary, without recording
// request bodies, authorization headers, successful payloads or raw error bodies.
export async function requestJSON(path, options = {}) {
  try {
    const response = await fetch(path, options);
    if (!response.ok) {
      let code = '';
      try {
        const payload = await response.json();
        if (typeof payload?.error?.code === 'string' && /^[A-Z0-9_]{1,64}$/.test(payload.error.code)) code = payload.error.code;
      } catch { /* The HTTP status remains the actual failure. */ }
      const error = new Error('Request rejected (' + response.status + ')' + (code ? ': ' + code : ''));
      error.status=response.status;
      capture(error, 'REST', {location: safeLocation(path), status: response.status, code});
      throw error;
    }
    return response.status === 204 ? null : await response.json();
  } catch (error) {
    capture(error, 'REST', {location: safeLocation(path)});
    throw error;
  }
}
function snapshot() {
  return {
    version: 1, page: location.pathname, capturedAt: new Date().toISOString(),
    backend,
    browser: {records: records.map(row => ({...row})), omitted}
  };
}
async function refresh() {
  if (backendEnabled) {
    try {
      backend = {status: 'available', ...await requestJSON('/rest/diagnostics/errors')};
    } catch (error) {
      backend = {status: 'unavailable', message: clean(error.message)};
    }
  }
  notify();
}
async function mount() {
  try {
    const {createWebGUI} = await import('/lib/webgui/webgui.js');
    const gui = createWebGUI({document, theme: null});
    const host = gui.h('div', {className: 'wg-diagnostic-host'});
    document.body.append(host);
    gui.diagnosticsPanel({
      host, filename: 'aigmos-errors.json', snapshot, refresh,
      count: () => (backend.total ?? 0) + records.reduce((n, row) => n + (row.repeats ?? 1), 0),
      subscribe: listener => { subscribers.add(listener); return () => subscribers.delete(listener); },
      onError: error => capture(error, 'Diagnostic panel')
    });
  } catch (error) { capture(error, 'Diagnostic panel bootstrap'); }
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount, {once: true});
else mount();
