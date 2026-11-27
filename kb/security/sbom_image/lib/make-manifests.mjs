// Read, as text, what a person wrote in each manifest of the input: which
// packages the repository itself consists of, and which dependencies each one
// names. The lock file next to a manifest is read only to learn which version
// a written name was resolved to. Nothing is run and nothing is fetched.
//
// One record per package of the repository:
//   { ecosystem, name, version, manifest, lock, declared, listed, reason, foldAnyVersion }
// `declared` is the list of written dependencies, or null when this code does
// not read that kind of manifest (`reason` then says why). `listed` is what the
// manifest itself lists by name and version, asked for or not (go.mod only).
// Each entry of `declared` is one of
//   { name, own: <manifest path of another package of the repository> }
//   { name, candidates: [{ name, version }, ...] }   first one found wins
//   { name, byName: true }                            the one component of that name from this lock
//   { name, missing: <why no version is known> }
import { lstatSync, readFileSync, realpathSync } from 'node:fs';
import { join, posix } from 'node:path';

import TOML from '@iarna/toml';
import YAML from 'yaml';

const MAX_BYTES = 64 * 1024 * 1024;
const JS_SECTIONS = ['dependencies', 'devDependencies', 'optionalDependencies'];
const CARGO_SECTIONS = ['dependencies', 'dev-dependencies', 'build-dependencies'];

function isObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

// A repo-relative path joined and tidied; undefined when it leaves the input.
function inside(...parts) {
  const path = posix.normalize(posix.join(...parts.filter((p) => p !== '')));
  if (path === '..' || path.startsWith('../') || posix.isAbsolute(path)) return undefined;
  return path === '.' ? '' : path.replace(/\/+$/, '');
}

function dirOf(path) {
  const dir = posix.dirname(path);
  return dir === '.' ? '' : dir;
}

// The text of a regular file inside the input, or undefined. A symbolic link
// is not read, and neither is a file reached through one.
function makeReader(srcDir) {
  const root = realpathSync(srcDir);
  return (rel) => {
    if (rel === undefined || rel === '') return undefined;
    const path = join(root, ...rel.split('/'));
    try {
      const info = lstatSync(path);
      if (!info.isFile() || info.size > MAX_BYTES) return undefined;
      // No part of the path may be a link: the real path is the path itself.
      if (realpathSync(path) !== path) return undefined;
      return readFileSync(path, 'utf8');
    } catch (err) {
      return undefined;
    }
  };
}

function parse(text, how) {
  if (text === undefined) return undefined;
  try {
    const value = how(text);
    return isObject(value) ? value : undefined;
  } catch (err) {
    return undefined;
  }
}

const asJson = (text) => JSON.parse(text);
const asToml = (text) => TOML.parse(text);
const asYaml = (text) => YAML.parse(text);

function unread(ecosystem, manifest, lock, name, reason) {
  return { ecosystem, name, version: '', manifest, lock, declared: null, reason };
}

// --- JavaScript ----------------------------------------------------------

function jsNames(pkg) {
  const names = new Set();
  for (const section of JS_SECTIONS) {
    if (isObject(pkg[section])) for (const name of Object.keys(pkg[section])) names.add(name);
  }
  return [...names].sort();
}

function jsPackage(read, manifest, lock, fallbackName) {
  const pkg = parse(read(manifest), asJson);
  if (!pkg) return unread('npm', manifest, lock, fallbackName, `${manifest} is missing or is not JSON`);
  return {
    ecosystem: 'npm',
    name: typeof pkg.name === 'string' && pkg.name !== '' ? pkg.name : fallbackName,
    version: typeof pkg.version === 'string' ? pkg.version : '',
    manifest,
    lock,
    declared: [],
    names: jsNames(pkg),
    workspaces: pkg.workspaces !== undefined,
  };
}

function npmLock(read, lockPath) {
  const dir = dirOf(lockPath);
  const rootManifest = inside(dir, 'package.json');
  const lock = parse(read(lockPath), asJson);
  const fallback = posix.basename(dir) || 'package';
  if (!lock || !isObject(lock.packages)) {
    const one = jsPackage(read, rootManifest, lockPath, fallback);
    return [{ ...one, declared: null, reason: `${lockPath} has no "packages" table (an old lock file format)` }];
  }
  const packages = lock.packages;
  const isOwn = (key) => !/(^|\/)node_modules\//.test(key) && !packages[key].link;
  const out = [];
  for (const key of Object.keys(packages).filter(isOwn).sort()) {
    const manifest = inside(dir, key, 'package.json');
    if (manifest === undefined) continue;
    const own = jsPackage(read, manifest, lockPath, packages[key].name || posix.basename(key) || fallback);
    if (own.declared === null) {
      out.push(own);
      continue;
    }
    for (const name of own.names) {
      // Node's own lookup: the nearest node_modules going up from the package.
      let base = key;
      let hit;
      for (;;) {
        const candidate = `${base === '' ? '' : `${base}/`}node_modules/${name}`;
        if (packages[candidate]) {
          hit = packages[candidate];
          break;
        }
        if (base === '') break;
        base = base.includes('/') ? base.slice(0, base.lastIndexOf('/')) : '';
      }
      if (!hit) own.declared.push({ name, missing: 'not in the lock file' });
      else if (hit.link) {
        const target = typeof hit.resolved === 'string' ? inside(dir, hit.resolved, 'package.json') : undefined;
        own.declared.push(target ? { name, own: target } : { name, missing: 'a link the lock file does not resolve' });
      } else if (typeof hit.version !== 'string') own.declared.push({ name, missing: 'no version in the lock file' });
      else own.declared.push({ name, candidates: [{ name: typeof hit.name === 'string' ? hit.name : name, version: hit.version }] });
    }
    out.push(own);
  }
  return out;
}

function pnpmLock(read, lockPath) {
  const dir = dirOf(lockPath);
  const lock = parse(read(lockPath), asYaml);
  const fallback = posix.basename(dir) || 'package';
  if (!lock) return [unread('npm', inside(dir, 'package.json'), lockPath, fallback, `${lockPath} is not YAML`)];
  const importers = isObject(lock.importers) ? lock.importers : { '.': lock };
  const out = [];
  for (const key of Object.keys(importers).sort()) {
    const at = inside(dir, key);
    const manifest = at === undefined ? undefined : inside(at, 'package.json');
    if (manifest === undefined || !isObject(importers[key])) continue;
    const own = jsPackage(read, manifest, lockPath, posix.basename(at) || fallback);
    if (own.declared === null) {
      out.push(own);
      continue;
    }
    for (const name of own.names) {
      let spec;
      for (const section of JS_SECTIONS) {
        const table = importers[key][section];
        if (isObject(table) && table[name] !== undefined) spec = table[name];
      }
      const version = typeof spec === 'string' ? spec : isObject(spec) ? spec.version : undefined;
      if (typeof version !== 'string') {
        own.declared.push({ name, missing: 'not under this importer in the lock file' });
        continue;
      }
      if (version.startsWith('link:')) {
        const target = inside(at, version.slice(5), 'package.json');
        own.declared.push(target ? { name, own: target } : { name, missing: 'a link that leaves the repository' });
        continue;
      }
      // "4.3.4", "4.3.4(peer@1.0.0)", "4.3.4_peer@1.0.0", or another package
      // under this name: "other@1.0.0", "/other@1.0.0", "npm:other@1.0.0".
      const bare = version.replace(/\(.*$/, '').replace(/_.*$/, '');
      const alias = /^\/?(?:npm:)?(@?[^@]+)@([^@]+)$/.exec(bare);
      if (/^\d[^@/:]*$/.test(bare)) own.declared.push({ name, candidates: [{ name, version: bare }] });
      else if (alias) own.declared.push({ name, candidates: [{ name: alias[1], version: alias[2] }] });
      else own.declared.push({ name, byName: true });
    }
    out.push(own);
  }
  return out;
}

// --- Go ------------------------------------------------------------------

function unquote(word) {
  return word.replace(/^["`]|["`]$/g, '');
}

function parseGoMod(text) {
  const mod = { module: undefined, requires: [], replaces: [] };
  let block;
  for (const rawLine of text.split('\n')) {
    const indirect = /\/\/\s*indirect\b/.test(rawLine);
    const line = rawLine.replace(/\/\/.*$/, '').trim();
    if (line === '') continue;
    if (block) {
      if (line === ')') {
        block = undefined;
        continue;
      }
      take(block, line, indirect);
      continue;
    }
    const open = /^(\w+)\s*\($/.exec(line);
    if (open) {
      block = open[1];
      continue;
    }
    const single = /^(\w+)\s+(.+)$/.exec(line);
    if (single) take(single[1], single[2], indirect);
  }
  return mod;

  function take(verb, rest, indirect) {
    const words = rest.split(/\s+/).map(unquote);
    if (verb === 'module') mod.module = words[0];
    else if (verb === 'require' && words.length >= 2) mod.requires.push({ name: words[0], version: words[1], indirect });
    else if (verb === 'replace') {
      const arrow = words.indexOf('=>');
      if (arrow < 1 || arrow + 1 >= words.length) return;
      mod.replaces.push({
        from: words[0],
        fromVersion: arrow === 2 ? words[1] : undefined,
        to: words[arrow + 1],
        toVersion: words[arrow + 2],
      });
    }
  }
}

function isLocalPath(target) {
  return target.startsWith('./') || target.startsWith('../') || target === '.' || target === '..' || target.startsWith('/');
}

function goMod(read, modPath, allGoMods) {
  const dir = dirOf(modPath);
  const text = read(modPath);
  const fallback = posix.basename(dir) || 'module';
  if (text === undefined) return [unread('golang', modPath, modPath, fallback, `${modPath} could not be read`)];
  const mod = parseGoMod(text);
  if (!mod.module) return [unread('golang', modPath, modPath, fallback, `${modPath} names no module`)];
  const own = { ecosystem: 'golang', name: mod.module, version: '', manifest: modPath, lock: modPath, declared: [], listed: [], localTargets: [] };
  for (const req of mod.requires) {
    const replace = mod.replaces.find((r) => r.from === req.name && (r.fromVersion === undefined || r.fromVersion === req.version));
    let entry;
    if (!replace) entry = { name: req.name, candidates: [{ name: req.name, version: req.version }] };
    else if (isLocalPath(replace.to)) {
      const target = replace.to.startsWith('/') ? undefined : inside(dir, replace.to, 'go.mod');
      if (target !== undefined && allGoMods.has(target)) {
        entry = { name: req.name, own: target };
        own.localTargets.push(target);
      } else entry = { name: req.name, missing: 'replaced by a folder that is not a module of this repository' };
    } else {
      entry = {
        name: req.name,
        candidates: [
          { name: replace.to, version: replace.toVersion },
          { name: req.name, version: replace.toVersion },
          { name: req.name, version: req.version },
        ].filter((c) => c.version !== undefined),
      };
    }
    // Every line is a module this file lists; an "// indirect" one is not
    // something a person asked for.
    if (entry.candidates) own.listed.push({ name: entry.name, candidates: entry.candidates });
    if (!req.indirect) own.declared.push(entry);
  }
  return [own];
}

// --- Rust ----------------------------------------------------------------

function cargoDeclared(toml, workspaceDeps) {
  const names = new Set();
  const tables = [toml];
  if (isObject(toml.target)) for (const cfg of Object.values(toml.target)) if (isObject(cfg)) tables.push(cfg);
  for (const table of tables) {
    for (const section of CARGO_SECTIONS) {
      if (!isObject(table[section])) continue;
      for (const [key, value] of Object.entries(table[section])) {
        let crate = key;
        if (isObject(value)) {
          if (typeof value.package === 'string') crate = value.package;
          else if (value.workspace === true && isObject(workspaceDeps[key]) && typeof workspaceDeps[key].package === 'string') {
            crate = workspaceDeps[key].package;
          }
        }
        names.add(crate);
      }
    }
  }
  return [...names].sort();
}

function cargoLock(read, lockPath, cargoTomls) {
  const dir = dirOf(lockPath);
  const lock = parse(read(lockPath), asToml);
  const fallback = posix.basename(dir) || 'crate';
  if (!lock || !Array.isArray(lock.package)) {
    return [unread('cargo', inside(dir, 'Cargo.toml'), lockPath, fallback, `${lockPath} is not a Cargo lock file this code reads`)];
  }
  const rootToml = parse(read(inside(dir, 'Cargo.toml')), asToml) || {};
  const workspace = isObject(rootToml.workspace) ? rootToml.workspace : {};
  const workspaceDeps = isObject(workspace.dependencies) ? workspace.dependencies : {};
  const workspaceVersion = isObject(workspace.package) && typeof workspace.package.version === 'string' ? workspace.package.version : '';

  // Every Cargo.toml under this lock's folder that describes a package.
  const tomlByName = new Map();
  for (const path of cargoTomls) {
    if (dir !== '' && !path.startsWith(`${dir}/`)) continue;
    const toml = parse(read(path), asToml);
    if (!toml || !isObject(toml.package) || typeof toml.package.name !== 'string') continue;
    if (!tomlByName.has(toml.package.name)) tomlByName.set(toml.package.name, { path, toml });
  }

  const byName = new Map();
  for (const pkg of lock.package) {
    if (!isObject(pkg) || typeof pkg.name !== 'string') continue;
    if (!byName.has(pkg.name)) byName.set(pkg.name, []);
    byName.get(pkg.name).push(pkg);
  }
  const isLocal = (pkg) => pkg.source === undefined;
  const manifestOf = (pkg) => (tomlByName.has(pkg.name) ? tomlByName.get(pkg.name).path : `${lockPath}#${pkg.name}`);

  const out = [];
  for (const pkg of lock.package.filter((p) => isObject(p) && typeof p.name === 'string' && isLocal(p))) {
    const found = tomlByName.get(pkg.name);
    const version = typeof pkg.version === 'string' ? pkg.version : workspaceVersion;
    if (!found) {
      out.push({ ...unread('cargo', manifestOf(pkg), lockPath, pkg.name, `no Cargo.toml of the package ${pkg.name} was found`), version });
      continue;
    }
    const own = { ecosystem: 'cargo', name: pkg.name, version, manifest: found.path, lock: lockPath, declared: [] };
    // The lock lists this package's dependencies as "name", "name version" or
    // "name version (source)".
    const locked = (Array.isArray(pkg.dependencies) ? pkg.dependencies : [])
      .filter((d) => typeof d === 'string')
      .map((d) => d.split(' '));
    for (const name of cargoDeclared(found.toml, workspaceDeps)) {
      const hits = locked.filter((words) => words[0] === name);
      if (hits.length === 0) {
        own.declared.push({ name, missing: 'not among this package\'s dependencies in the lock file' });
        continue;
      }
      for (const words of hits) {
        const same = byName.get(name) || [];
        const target = words[1] !== undefined ? same.find((p) => p.version === words[1]) : same.length === 1 ? same[0] : undefined;
        if (!target) own.declared.push({ name, missing: 'the lock file does not say which version' });
        else if (isLocal(target)) own.declared.push({ name, own: manifestOf(target) });
        else own.declared.push({ name, candidates: [{ name, version: target.version }] });
      }
    }
    out.push(own);
  }

  // The lock file's own graph between the packages from outside: which exact
  // version each one depends on. The generator loses these where a crate is
  // locked in more than one version.
  const nodes = [];
  for (const pkg of lock.package.filter((p) => isObject(p) && typeof p.name === 'string' && typeof p.version === 'string' && !isLocal(p))) {
    const deps = [];
    for (const words of (Array.isArray(pkg.dependencies) ? pkg.dependencies : []).filter((d) => typeof d === 'string').map((d) => d.split(' '))) {
      const same = byName.get(words[0]) || [];
      const target = words[1] !== undefined ? same.find((p) => p.version === words[1]) : same.length === 1 ? same[0] : undefined;
      if (!target) deps.push({ name: words[0], version: undefined });
      else if (isLocal(target)) deps.push({ name: target.name, own: manifestOf(target) });
      else deps.push({ name: target.name, version: target.version });
    }
    nodes.push({ name: pkg.name, version: pkg.version, deps });
  }
  out.lockGraph = { ecosystem: 'cargo', lock: lockPath, nodes };
  return out;
}

// --- Python (uv) ---------------------------------------------------------

export function pypiName(name) {
  return String(name).toLowerCase().replace(/[-_.]+/g, '-');
}

function requirementName(text) {
  const match = /^\s*([A-Za-z0-9][A-Za-z0-9._-]*)/.exec(String(text));
  return match ? pypiName(match[1]) : undefined;
}

function pyprojectNames(toml) {
  const names = new Set();
  const add = (list) => {
    if (!Array.isArray(list)) return;
    for (const item of list) {
      if (typeof item !== 'string') continue;
      const name = requirementName(item);
      if (name) names.add(name);
    }
  };
  const project = isObject(toml.project) ? toml.project : {};
  add(project.dependencies);
  if (isObject(project['optional-dependencies'])) Object.values(project['optional-dependencies']).forEach(add);
  if (isObject(toml['dependency-groups'])) Object.values(toml['dependency-groups']).forEach(add);
  if (isObject(toml.tool) && isObject(toml.tool.uv)) add(toml.tool.uv['dev-dependencies']);
  return [...names].sort();
}

function uvLock(read, lockPath) {
  const dir = dirOf(lockPath);
  const lock = parse(read(lockPath), asToml);
  const fallback = posix.basename(dir) || 'project';
  if (!lock || !Array.isArray(lock.package)) {
    return [unread('pypi', inside(dir, 'pyproject.toml'), lockPath, fallback, `${lockPath} is not a uv lock file this code reads`)];
  }
  const packages = lock.package.filter((p) => isObject(p) && typeof p.name === 'string');
  const localPath = (pkg) => {
    if (!isObject(pkg.source)) return undefined;
    for (const kind of ['virtual', 'editable', 'directory']) {
      if (typeof pkg.source[kind] === 'string') return pkg.source[kind];
    }
    return undefined;
  };
  const manifestOf = (pkg) => inside(dir, localPath(pkg), 'pyproject.toml');
  const byName = new Map();
  for (const pkg of packages) {
    const key = pypiName(pkg.name);
    if (!byName.has(key)) byName.set(key, []);
    byName.get(key).push(pkg);
  }

  const out = [];
  for (const pkg of packages.filter((p) => localPath(p) !== undefined)) {
    const manifest = manifestOf(pkg);
    const version = typeof pkg.version === 'string' ? pkg.version : '';
    const toml = parse(read(manifest), asToml);
    if (!toml) {
      out.push({ ...unread('pypi', manifest || `${lockPath}#${pkg.name}`, lockPath, pkg.name, `the pyproject.toml of ${pkg.name} is missing or is not TOML this code reads`), version });
      continue;
    }
    const own = { ecosystem: 'pypi', name: pkg.name, version, manifest, lock: lockPath, declared: [] };
    const locked = [];
    const take = (list) => {
      if (Array.isArray(list)) for (const item of list) if (isObject(item) && typeof item.name === 'string') locked.push(item);
    };
    take(pkg.dependencies);
    for (const key of ['optional-dependencies', 'dev-dependencies']) {
      if (isObject(pkg[key])) Object.values(pkg[key]).forEach(take);
    }
    for (const name of pyprojectNames(toml)) {
      const hits = locked.filter((item) => pypiName(item.name) === name);
      const same = byName.get(name) || [];
      const targets = new Set();
      for (const item of hits) {
        const target = typeof item.version === 'string' ? same.find((p) => p.version === item.version) : same.length === 1 ? same[0] : undefined;
        if (target) targets.add(target);
      }
      if (hits.length === 0 && same.length === 1) targets.add(same[0]);
      if (targets.size === 0) {
        own.declared.push({ name, missing: 'the lock file does not say which version' });
        continue;
      }
      for (const target of targets) {
        if (localPath(target) !== undefined) {
          const other = manifestOf(target);
          own.declared.push(other ? { name, own: other } : { name, missing: 'a local package outside the repository' });
        } else own.declared.push({ name, candidates: [{ name, version: target.version }] });
      }
    }
    out.push(own);
  }
  return out;
}

// --- Not read ------------------------------------------------------------

// The lock file is the generator's to read; which of its packages a person
// asked for is not worked out for these.
function notRead(read, lockPath, ecosystem, manifestName) {
  const dir = dirOf(lockPath);
  const manifest = inside(dir, manifestName);
  let name = posix.basename(dir) || 'package';
  let version = '';
  const doc = parse(read(manifest), manifestName.endsWith('.json') ? asJson : asToml);
  if (doc) {
    const meta = manifestName.endsWith('.json') ? doc : isObject(doc.project) ? doc.project : isObject(doc.tool) && isObject(doc.tool.poetry) ? doc.tool.poetry : {};
    if (typeof meta.name === 'string' && meta.name !== '') name = meta.name;
    if (typeof meta.version === 'string') version = meta.version;
  }
  return [{
    ...unread(ecosystem, manifest, lockPath, name, `direct dependencies are not worked out for ${posix.basename(lockPath)}`),
    version,
  }];
}

function buildFile(path) {
  const dir = dirOf(path);
  return unread('maven', path, path, dir === '' ? '.' : dir, `${posix.basename(path)} is resolved only by its build tool, which is not run`);
}

// found: the result of detectManifests. Returns { packages, lockGraphs }:
// the packages of the repository, one per manifest, ordered by manifest path,
// and for the lock files whose graph is read here, that graph.
export function readOwnPackages(srcDir, found) {
  const read = makeReader(srcDir);
  const goMods = new Set(found.readable.filter((m) => posix.basename(m.path) === 'go.mod').map((m) => m.path));
  const cargoTomls = found.written.filter((m) => posix.basename(m.path) === 'Cargo.toml').map((m) => m.path);
  const all = [];
  const lockGraphs = [];
  for (const { path } of found.readable) {
    const file = posix.basename(path);
    if (file === 'package-lock.json' || file === 'npm-shrinkwrap.json') all.push(...npmLock(read, path));
    else if (file === 'pnpm-lock.yaml') all.push(...pnpmLock(read, path));
    else if (file === 'yarn.lock') all.push(...notRead(read, path, 'npm', 'package.json'));
    else if (file === 'go.mod') all.push(...goMod(read, path, goMods));
    else if (file === 'Cargo.lock') {
      const crates = cargoLock(read, path, cargoTomls);
      all.push(...crates);
      if (crates.lockGraph) lockGraphs.push(crates.lockGraph);
    }
    else if (file === 'uv.lock') all.push(...uvLock(read, path));
    else if (file === 'poetry.lock' || file === 'pdm.lock') all.push(...notRead(read, path, 'pypi', 'pyproject.toml'));
  }
  for (const { path } of found.buildFiles) all.push(buildFile(path));

  // A Go module that another module of the repository replaces by its folder
  // shows up in the generator's output as a dependency at some version.
  const replaced = new Set(all.flatMap((own) => own.localTargets || []));
  const seen = new Set();
  const out = [];
  for (const own of all.sort((a, b) => (a.manifest < b.manifest ? -1 : a.manifest > b.manifest ? 1 : 0))) {
    if (own.manifest === undefined || seen.has(own.manifest)) continue;
    seen.add(own.manifest);
    out.push({
      ecosystem: own.ecosystem,
      name: own.name,
      version: own.version || '',
      manifest: own.manifest,
      lock: own.lock,
      declared: own.declared,
      listed: own.listed || [],
      reason: own.reason,
      foldAnyVersion: own.ecosystem === 'golang' && replaced.has(own.manifest),
    });
  }
  return { packages: out, lockGraphs };
}
