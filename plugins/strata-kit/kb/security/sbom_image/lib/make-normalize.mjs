// Make the file the same for the same input: machine folders become relative
// paths, lists get one order, and the serial number is a fingerprint of the
// content. Only metadata.timestamp says when the file was made.
import { createHash } from 'node:crypto';

function byText(a, b) {
  return a < b ? -1 : a > b ? 1 : 0;
}

// Machine-specific folders become relative: `prefixes` maps an absolute
// folder to what replaces it ('' for the input, so its files read as
// repo-relative paths). The generator writes some paths relative to the
// folder it runs in instead; `fromWork` is the input as seen from there, and
// a value that starts with it loses that start.
export function scrub(value, prefixes, fromWork) {
  if (typeof value === 'string') {
    let out = value;
    if (fromWork && out === fromWork) return '.';
    if (fromWork && out.startsWith(`${fromWork}/`)) out = out.slice(fromWork.length + 1);
    for (const [abs, replacement] of prefixes) {
      if (!out.includes(abs)) continue;
      out = out.split(`${abs}/`).join(replacement === '' ? '' : `${replacement}/`);
      // The folder itself, but not a sibling whose name merely starts the same.
      const parts = out.split(abs);
      out = parts[0];
      for (let i = 1; i < parts.length; i += 1) {
        const sibling = /^[A-Za-z0-9_.-]/.test(parts[i]);
        out += (sibling ? abs : replacement === '' ? '.' : replacement) + parts[i];
      }
    }
    return out;
  }
  if (Array.isArray(value)) return value.map((item) => scrub(item, prefixes, fromWork));
  if (value !== null && typeof value === 'object') {
    const out = {};
    for (const key of Object.keys(value)) out[key] = scrub(value[key], prefixes, fromWork);
    return out;
  }
  return value;
}

function refOf(component) {
  return String(component['bom-ref'] || component.purl || component.name || '');
}

function sortComponents(list) {
  if (!Array.isArray(list)) return list;
  for (const component of list) {
    if (component && Array.isArray(component.components)) {
      component.components = sortComponents(component.components);
    }
  }
  return [...list].sort((a, b) => byText(refOf(a), refOf(b)));
}

function sortDependencies(list) {
  if (!Array.isArray(list)) return list;
  for (const entry of list) {
    for (const key of ['dependsOn', 'provides']) {
      if (Array.isArray(entry[key])) entry[key] = [...entry[key]].sort(byText);
    }
  }
  return [...list].sort((a, b) => byText(String(a.ref), String(b.ref)));
}

function uuidFrom(hex) {
  const variant = ((parseInt(hex[16], 16) & 0x3) | 0x8).toString(16);
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-5${hex.slice(13, 16)}-${variant}${hex.slice(17, 20)}-${hex.slice(20, 32)}`;
}

// doc: the document in its standard shape (make-graph.mjs), paths already
// relative. generatedAt: the one value that differs between two runs.
export function normalize(doc, generatedAt) {
  doc.components = sortComponents(doc.components);
  doc.dependencies = sortDependencies(doc.dependencies);
  if (doc.metadata === null || typeof doc.metadata !== 'object') doc.metadata = {};
  if (doc.metadata.component && Array.isArray(doc.metadata.component.components)) {
    doc.metadata.component.components = sortComponents(doc.metadata.component.components);
  }
  if (Array.isArray(doc.compositions)) {
    for (const entry of doc.compositions) {
      if (Array.isArray(entry.dependencies)) entry.dependencies = [...entry.dependencies].sort(byText);
    }
  }

  // The generator's own note is a sentence with today's date in it; it says
  // nothing the document does not already say.
  if (Array.isArray(doc.annotations)) {
    doc.annotations = doc.annotations.filter((a) => a && a['bom-ref'] !== 'metadata-annotations');
    if (doc.annotations.length === 0) delete doc.annotations;
  }

  // The serial number is a fingerprint of everything that does not change
  // between two runs on the same input.
  delete doc.metadata.timestamp;
  delete doc.serialNumber;
  const fingerprint = createHash('sha256').update(JSON.stringify(doc)).digest('hex');

  const ordered = {};
  for (const key of ['bomFormat', 'specVersion']) {
    if (doc[key] !== undefined) ordered[key] = doc[key];
  }
  ordered.serialNumber = `urn:uuid:${uuidFrom(fingerprint)}`;
  for (const key of Object.keys(doc)) {
    if (!(key in ordered)) ordered[key] = doc[key];
  }
  ordered.metadata = { timestamp: generatedAt, ...doc.metadata };
  return ordered;
}
