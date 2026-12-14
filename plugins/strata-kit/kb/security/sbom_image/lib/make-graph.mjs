// Move what the generator found into the standard CycloneDX places, so that a
// reader needs no tool-specific property:
//   metadata.component              the repository at one commit
//   metadata.component.components   the packages the repository consists of
//   components                      dependencies from outside only
//   dependencies                    repository -> its packages -> what each one names in its manifest
//   compositions                    which packages' direct dependencies are settled ("complete") or not ("unknown")
//   evidence.occurrences            the manifest or lock file a component was read from
// No component is added: a written dependency the generator did not list
// makes its package "unknown" instead.
import { pypiName } from './make-manifests.mjs';

function byText(a, b) {
  return a < b ? -1 : a > b ? 1 : 0;
}

function decode(text) {
  try {
    return decodeURIComponent(text);
  } catch (err) {
    return text;
  }
}

// { type, name, version } of a package URL; name carries its namespace.
export function parsePurl(purl) {
  if (typeof purl !== 'string' || !purl.startsWith('pkg:')) return undefined;
  const body = purl.slice(4).split('#')[0].split('?')[0];
  const slash = body.indexOf('/');
  if (slash < 1) return undefined;
  const type = body.slice(0, slash).toLowerCase();
  const rest = body.slice(slash + 1);
  const at = rest.lastIndexOf('@');
  const name = decode(at > 0 ? rest.slice(0, at) : rest);
  const version = at > 0 ? decode(rest.slice(at + 1)) : '';
  return { type, name: type === 'pypi' ? pypiName(name) : name, version };
}

function nameKey(ecosystem, name) {
  return `${ecosystem}/${ecosystem === 'pypi' ? pypiName(name) : name}`;
}

function propertyOf(component, name) {
  const hit = (component.properties || []).find((p) => p && p.name === name);
  return hit ? hit.value : undefined;
}

// The manifests of the input a component was read from, by what the generator
// recorded; anything that is not one of the detected files is left out.
function locationsOf(component, known) {
  const found = new Set();
  const identity = component.evidence && component.evidence.identity;
  for (const item of Array.isArray(identity) ? identity : identity ? [identity] : []) {
    for (const method of item.methods || []) if (known.has(method.value)) found.add(method.value);
  }
  for (const prop of component.properties || []) {
    if (prop && prop.name === 'SrcFile' && known.has(prop.value)) found.add(prop.value);
  }
  return [...found].sort(byText);
}

// raw: the generator's document, machine paths already made relative.
// facts: { repo, commit, committedAt }. own: the result of readOwnPackages().
// manifests: repo-relative paths of the files the generator was given.
export function toStandard(raw, facts, own, manifests) {
  const known = new Set(manifests);
  const rawComponents = Array.isArray(raw.components) ? raw.components : [];
  const packages = own.packages.map((p) => ({ ...p }));

  const locations = new Map();
  for (const component of rawComponents) locations.set(component, locationsOf(component, known));

  // 1. Which entries of the generator are the repository's own packages.
  const toOwn = new Map(); // generator ref -> package
  const taken = new Set();
  const walk = (component) => {
    if (!component || typeof component !== 'object') return;
    const id = parsePurl(component.purl) || parsePurl(component['bom-ref']);
    const ref = component['bom-ref'];
    if (ref !== undefined) {
      const same = id ? packages.filter((p) => p.ecosystem === id.type && nameKey(p.ecosystem, p.name) === nameKey(id.type, id.name)) : [];
      let match = same.find((p) => !taken.has(p) && p.version === id.version) || same.find((p) => !taken.has(p)) || same[0];
      if (!match) {
        match = {
          ecosystem: id ? id.type : 'generic',
          name: id ? id.name : String(component.name || ref),
          version: id ? id.version : String(component.version || ''),
          manifest: undefined,
          lock: undefined,
          declared: null,
          reason: 'named by the generator; no manifest of it was read',
          toolOnly: true,
        };
        packages.push(match);
      }
      taken.add(match);
      toOwn.set(ref, match);
    }
    for (const child of component.components || []) walk(child);
  };
  walk(raw.metadata && raw.metadata.component);

  // A package of the repository that the generator also lists as a dependency
  // (a workspace member, a module replaced by its own folder) is not one.
  const outside = [];
  for (const component of rawComponents) {
    const id = parsePurl(component.purl);
    const match = id && packages.find((p) =>
      p.ecosystem === id.type && nameKey(p.ecosystem, p.name) === nameKey(id.type, id.name) &&
      (p.foldAnyVersion || (p.version !== '' && p.version === id.version && locations.get(component).includes(p.lock))));
    if (match) toOwn.set(component['bom-ref'], match);
    else outside.push(component);
  }

  // 2. Names for the repository and its packages.
  const rootRef = `${facts.repo}@${facts.commit}`;
  const used = new Set(outside.map((c) => c['bom-ref']));
  used.add(rootRef);
  for (const pkg of packages) {
    const real = pkg.ecosystem !== 'maven' && pkg.ecosystem !== 'generic';
    const base = real ? `pkg:${pkg.ecosystem}/${pkg.name}${pkg.version ? `@${pkg.version}` : ''}` : `${pkg.ecosystem}:${pkg.manifest || pkg.name}`;
    pkg.purl = real && pkg.version !== '' && !used.has(base) ? base : undefined;
    pkg.ref = used.has(base) ? `${base}#${pkg.manifest || pkg.name}` : base;
    used.add(pkg.ref);
  }
  const mapRef = (ref) => (toOwn.has(ref) ? toOwn.get(ref).ref : ref);

  // 3. What the generator said depends on what, in the new names.
  const edges = new Map();
  for (const entry of Array.isArray(raw.dependencies) ? raw.dependencies : []) {
    if (!entry || entry.ref === undefined) continue;
    const from = mapRef(entry.ref);
    if (!edges.has(from)) edges.set(from, new Set());
    for (const target of entry.dependsOn || []) {
      const to = mapRef(target);
      if (to !== from) edges.get(from).add(to);
    }
  }

  // A top entry the generator made up from the folder's name, with nothing
  // from outside under it, is not a package of the repository.
  const ownRefsAll = new Set(packages.map((p) => p.ref));
  for (const pkg of packages.filter((p) => p.toolOnly)) {
    const targets = [...(edges.get(pkg.ref) || [])].filter((ref) => !ownRefsAll.has(ref));
    if (targets.length > 0) continue;
    packages.splice(packages.indexOf(pkg), 1);
    edges.delete(pkg.ref);
    for (const set of edges.values()) set.delete(pkg.ref);
  }
  const ownRefs = new Set(packages.map((p) => p.ref));

  // 4. Each package's direct dependencies, as written in its manifest.
  const byKey = new Map();
  const byNameAtLock = new Map();
  const goIndirect = new Map();
  for (const component of outside) {
    const id = parsePurl(component.purl);
    if (!id) continue;
    const ref = component['bom-ref'];
    const key = `${nameKey(id.type, id.name)}@${id.version}`;
    if (!byKey.has(key)) byKey.set(key, []);
    byKey.get(key).push(ref);
    for (const location of locations.get(component)) {
      const at = `${nameKey(id.type, id.name)}|${location}`;
      if (!byNameAtLock.has(at)) byNameAtLock.set(at, []);
      byNameAtLock.get(at).push(ref);
    }
    if (id.type === 'golang') goIndirect.set(ref, propertyOf(component, 'cdx:go:indirect'));
  }
  const byManifest = new Map(packages.filter((p) => p.manifest !== undefined).map((p) => [p.manifest, p]));
  const findRefs = (ecosystem, candidates) => {
    for (const candidate of candidates) {
      const refs = byKey.get(`${nameKey(ecosystem, candidate.name)}@${candidate.version}`) || [];
      if (refs.length > 0) return refs;
    }
    return [];
  };

  // A manifest that lists a component by name and version is a place that
  // component was read from, also where the generator recorded only one of
  // several such manifests.
  const byRef = new Map(outside.map((c) => [c['bom-ref'], c]));
  let locationsFilled = 0;
  for (const pkg of packages) {
    for (const entry of pkg.listed || []) {
      for (const ref of findRefs(pkg.ecosystem, entry.candidates)) {
        const where = locations.get(byRef.get(ref));
        if (where.includes(pkg.lock)) continue;
        where.push(pkg.lock);
        where.sort(byText);
        locationsFilled += 1;
      }
    }
  }

  // Where a lock file's graph was read as text, it replaces the generator's
  // edges between the components of that lock; only edges change.
  const lockEdges = { added: 0, removed: 0, without_component: 0 };
  for (const graph of own.lockGraphs || []) {
    for (const node of graph.nodes) {
      for (const from of byKey.get(`${nameKey(graph.ecosystem, node.name)}@${node.version}`) || []) {
        const targets = new Set();
        for (const dep of node.deps) {
          let refs = [];
          if (dep.own !== undefined) refs = byManifest.has(dep.own) ? [byManifest.get(dep.own).ref] : [];
          else if (dep.version !== undefined) refs = byKey.get(`${nameKey(graph.ecosystem, dep.name)}@${dep.version}`) || [];
          if (refs.length === 0) lockEdges.without_component += 1;
          for (const ref of refs) if (ref !== from) targets.add(ref);
        }
        const before = edges.get(from) || new Set();
        for (const ref of targets) if (!before.has(ref)) lockEdges.added += 1;
        for (const ref of before) if (!targets.has(ref)) lockEdges.removed += 1;
        edges.set(from, targets);
      }
    }
  }

  const report = [];
  const direct = new Map();
  for (const pkg of packages) {
    const fromTool = edges.has(pkg.ref)
      ? new Set([...edges.get(pkg.ref)].filter((ref) => !ownRefs.has(ref) && (pkg.ecosystem !== 'golang' || goIndirect.get(ref) !== 'true')))
      : undefined;
    const row = {
      manifest: pkg.manifest || null,
      lock: pkg.lock || null,
      ecosystem: pkg.ecosystem,
      name: pkg.name,
      state: 'complete',
      written: 0,
      direct: 0,
      from_tool: 0,
      filled: 0,
      dropped: 0,
      missing: [],
    };
    let targets;
    if (pkg.declared === null) {
      row.state = 'unknown';
      row.reason = pkg.reason;
      row.written = null;
      targets = fromTool || new Set();
      row.from_tool = targets.size;
    } else {
      targets = new Set();
      const outsideTargets = new Set();
      row.written = new Set(pkg.declared.map((d) => d.name)).size;
      for (const entry of pkg.declared) {
        let refs = [];
        if (entry.own !== undefined) {
          const other = byManifest.get(entry.own);
          if (other && other !== pkg) refs = [other.ref];
        } else if (entry.candidates) {
          refs = findRefs(pkg.ecosystem, entry.candidates);
        } else if (entry.byName) {
          const hits = byNameAtLock.get(`${nameKey(pkg.ecosystem, entry.name)}|${pkg.lock}`) || [];
          if (hits.length === 1) refs = hits;
        }
        if (refs.length === 0) row.missing.push(entry.name);
        for (const ref of refs) {
          targets.add(ref);
          if (!ownRefs.has(ref)) outsideTargets.add(ref);
        }
      }
      row.missing = [...new Set(row.missing)].sort(byText);
      if (row.missing.length > 0) {
        row.state = 'unknown';
        row.reason = 'a written dependency has no component in the generator\'s output';
      }
      for (const ref of outsideTargets) {
        if (fromTool && fromTool.has(ref)) row.from_tool += 1;
        else row.filled += 1;
      }
      if (fromTool) for (const ref of fromTool) if (!outsideTargets.has(ref)) row.dropped += 1;
    }
    row.direct = [...targets].filter((ref) => !ownRefs.has(ref)).length;
    direct.set(pkg.ref, targets);
    pkg.state = row.state;
    report.push(row);
  }

  // 5. The document.
  const dependencies = [{ ref: rootRef, dependsOn: packages.map((p) => p.ref) }];
  for (const pkg of packages) dependencies.push({ ref: pkg.ref, dependsOn: [...direct.get(pkg.ref)] });
  for (const [ref, targets] of edges) {
    if (ref === rootRef || ownRefs.has(ref)) continue;
    dependencies.push({ ref, dependsOn: [...targets] });
  }

  const components = outside.map((component) => {
    const where = locations.get(component);
    if (where.length === 0) return component;
    return { ...component, evidence: { ...(component.evidence || {}), occurrences: where.map((location) => ({ location })) } };
  });

  const ownComponents = packages.map((pkg) => {
    const out = { type: 'application', 'bom-ref': pkg.ref, name: pkg.name };
    if (pkg.version !== '') out.version = pkg.version;
    if (pkg.purl) out.purl = pkg.purl;
    const where = [...new Set([pkg.manifest, pkg.lock].filter((p) => typeof p === 'string' && !p.includes('#')))];
    if (where.length > 0) out.evidence = { occurrences: where.map((location) => ({ location })) };
    return out;
  });

  const compositions = [];
  const settled = [rootRef, ...packages.filter((p) => p.state === 'complete').map((p) => p.ref)];
  compositions.push({ aggregate: 'complete', dependencies: settled });
  const open = packages.filter((p) => p.state !== 'complete').map((p) => p.ref);
  if (open.length > 0) compositions.push({ aggregate: 'unknown', dependencies: open });

  const doc = { ...raw };
  doc.metadata = { ...(raw.metadata && typeof raw.metadata === 'object' ? raw.metadata : {}) };
  doc.metadata.component = {
    type: 'application',
    'bom-ref': rootRef,
    name: facts.repo,
    version: facts.commit,
    pedigree: { commits: [{ uid: facts.commit, committer: { timestamp: facts.committedAt } }] },
    components: ownComponents,
  };
  doc.components = components;
  doc.dependencies = dependencies;
  doc.compositions = compositions;

  // Components no package of the repository leads to, however indirectly.
  const next = new Map(dependencies.map((d) => [d.ref, d.dependsOn]));
  const reached = new Set([rootRef]);
  const queue = [rootRef];
  while (queue.length > 0) {
    for (const target of next.get(queue.pop()) || []) {
      if (!reached.has(target)) {
        reached.add(target);
        queue.push(target);
      }
    }
  }
  const unreached = components.filter((c) => !reached.has(c['bom-ref'])).length;
  const unplaced = outside.filter((c) => locations.get(c).length === 0).length;

  return { doc, report, unreached, unplaced, lockEdges, locationsFilled };
}
