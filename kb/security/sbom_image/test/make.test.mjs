// Tests for bin/make.mjs, run without a container. Every input here is a
// fixture copied to a temporary folder; Go modules come from a file proxy
// inside the fixtures, so nothing leaves this machine.
//
// Fixture files carry a ".fx" suffix so that no tool — the generator
// included — takes them for manifests of the repository they live in.
//
// "Direct" is counted the way any reader of the file would: what the
// repository (metadata.component) or one of its packages
// (metadata.component.components) points at in `dependencies`, leaving out
// the packages themselves. No tool-specific property is read.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
  chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync,
  rmSync, statSync, symlinkSync, writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, dirname, join } from 'node:path';
import { after, before, test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { detectManifests } from '../lib/make-detect.mjs';
import { toStandard } from '../lib/make-graph.mjs';
import { readOwnPackages } from '../lib/make-manifests.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const pkgRoot = join(here, '..');
const makeBin = join(pkgRoot, 'bin', 'make.mjs');
const goGuard = join(pkgRoot, 'libexec', 'go');
const fixtures = join(here, 'fixtures');

const REPO = 'acme/widgets';
const COMMIT = '0123456789abcdef0123456789abcdef01234567';
const COMMITTED_AT = '2026-11-01T09:30:00+09:00';
const FACTS = ['--name', REPO, '--commit', COMMIT, '--committed-at', COMMITTED_AT];
const MARKER = 'SBOM_MARKER';
const SECRET = 'SBOM_MARKER_SECRET_VALUE';

let tmp;
let counter = 0;

before(() => {
  tmp = realpathSync(mkdtempSync(join(tmpdir(), 'sbom-make-test-')));
});
after(() => {
  rmSync(tmp, { recursive: true, force: true });
});

function fresh(label) {
  counter += 1;
  const dir = join(tmp, `${String(counter).padStart(2, '0')}-${label}`);
  mkdirSync(dir, { recursive: true });
  return dir;
}

// Copy a fixture into `dest`, dropping the ".fx" suffix.
function materialize(name, dest) {
  const copy = (from, to) => {
    mkdirSync(to, { recursive: true });
    for (const entry of readdirSync(from, { withFileTypes: true })) {
      if (entry.isDirectory()) copy(join(from, entry.name), join(to, entry.name));
      else cpSync(join(from, entry.name), join(to, entry.name.replace(/\.fx$/, '')));
    }
  };
  copy(join(fixtures, name), dest);
  return dest;
}

function srcOf(name) {
  return materialize(name, join(fresh(name), 'src'));
}

function put(dir, files) {
  for (const [path, content] of Object.entries(files)) {
    mkdirSync(dirname(join(dir, path)), { recursive: true });
    writeFileSync(join(dir, path), typeof content === 'string' ? content : `${JSON.stringify(content, null, 2)}\n`);
  }
  return dir;
}

// Every file under a folder with its size, modification time and content hash.
function snapshot(dir) {
  const rows = [];
  const walk = (rel) => {
    for (const entry of readdirSync(join(dir, rel), { withFileTypes: true })) {
      const path = rel === '' ? entry.name : `${rel}/${entry.name}`;
      if (entry.isDirectory()) {
        rows.push(`${path}/`);
        walk(path);
      } else if (entry.isSymbolicLink()) {
        rows.push(`${path} link`);
      } else {
        const info = statSync(join(dir, path));
        const hash = createHash('sha256').update(readFileSync(join(dir, path))).digest('hex');
        rows.push(`${path} ${info.size} ${info.mtimeMs} ${hash}`);
      }
    }
  };
  walk('');
  return rows.sort();
}

function make(args, env) {
  const result = spawnSync(process.execPath, [makeBin, ...args], {
    encoding: 'utf8',
    env: env || process.env,
  });
  return { code: result.status, out: result.stdout, err: result.stderr };
}

function makeOk(src, extra = FACTS, env) {
  const out = join(dirname(src), `out-${(counter += 1)}.cdx.json`);
  const result = make(['--src', src, '--out', out, ...extra], env);
  assert.equal(result.code, 0, `make failed: ${result.err}`);
  const text = readFileSync(out, 'utf8');
  return { out, text, doc: JSON.parse(text), said: JSON.parse(result.out), stdout: result.out, stderr: result.err };
}

function purls(doc) {
  return doc.components.map((c) => c.purl).sort();
}

function ownRefs(doc) {
  return (doc.metadata.component.components || []).map((c) => c['bom-ref']);
}

function dependsOn(doc, ref) {
  const entry = doc.dependencies.find((d) => d.ref === ref);
  return entry ? entry.dependsOn : undefined;
}

// Direct dependencies of the whole file, or of one package of the repository.
function direct(doc, ofRef) {
  const own = new Set(ownRefs(doc));
  const from = ofRef === undefined ? [doc.metadata.component['bom-ref'], ...own] : [ofRef];
  const set = new Set();
  for (const ref of from) for (const target of dependsOn(doc, ref) || []) if (!own.has(target)) set.add(target);
  return [...set].sort();
}

function aggregateOf(doc, ref) {
  const hits = (doc.compositions || []).filter((c) => (c.dependencies || []).includes(ref));
  assert.equal(hits.length, 1, `${ref} is in ${hits.length} compositions`);
  return hits[0].aggregate;
}

function locations(component) {
  return (((component.evidence || {}).occurrences) || []).map((o) => o.location);
}

function packageRow(said, manifest) {
  const row = said.packages.find((p) => p.manifest === manifest);
  assert.ok(row, `no package for ${manifest} in ${JSON.stringify(said.packages.map((p) => p.manifest))}`);
  return row;
}

// A stand-in GOROOT whose go records every call and then runs the real one.
// Returns undefined when this machine has no go.
function recordingGo(dir) {
  const real = spawnSync('go', ['env', 'GOROOT'], { encoding: 'utf8', cwd: tmp });
  if (real.error || real.status !== 0) return undefined;
  const realGo = join(real.stdout.trim(), 'bin', 'go');
  const root = join(dir, 'goroot');
  const front = join(dir, 'front');
  const log = join(dir, 'go-calls.log');
  mkdirSync(join(root, 'bin'), { recursive: true });
  mkdirSync(front, { recursive: true });
  writeFileSync(log, '');
  const script = `#!/bin/sh\nprintf '%s\\n' "$*" >> '${log}'\nif [ "$*" = "env GOROOT" ]; then echo '${root}'; exit 0; fi\nexec '${realGo}' "$@"\n`;
  for (const path of [join(root, 'bin', 'go'), join(front, 'go')]) {
    writeFileSync(path, script);
    chmodSync(path, 0o755);
  }
  return {
    env: {
      ...process.env,
      PATH: `${front}${delimiter}${process.env.PATH}`,
      GOPROXY: pathToFileURL(join(fixtures, 'go-proxy')).href,
      GOSUMDB: 'off',
      SBOM_NETWORK: 'on',
    },
    calls: () => readFileSync(log, 'utf8').split('\n').filter((l) => l !== '' && l !== 'env GOROOT'),
  };
}

function assertOnlyListing(calls) {
  assert.ok(calls.length > 0, 'go was never called');
  for (const call of calls) {
    assert.ok(/^(list -deps |mod graph$)/.test(call), `unexpected go call: ${call}`);
  }
}

test('npm: every package of the lock file, direct ones as written in package.json, no install script runs', () => {
  const src = srcOf('npm');
  const beforeRun = snapshot(src);
  const { doc, said } = makeOk(src);

  // package-lock.json has four entries under node_modules/: debug -> ms, once -> wrappy.
  assert.deepEqual(purls(doc), ['pkg:npm/debug@4.3.4', 'pkg:npm/ms@2.1.2', 'pkg:npm/once@1.4.0', 'pkg:npm/wrappy@1.0.2']);
  // package.json names two: debug (dependencies) and once (devDependencies).
  assert.deepEqual(direct(doc), ['pkg:npm/debug@4.3.4', 'pkg:npm/once@1.4.0']);
  assert.deepEqual(dependsOn(doc, 'pkg:npm/debug@4.3.4'), ['pkg:npm/ms@2.1.2']);
  assert.deepEqual(ownRefs(doc), ['pkg:npm/fixture-npm@1.0.0']);
  assert.equal(aggregateOf(doc, 'pkg:npm/fixture-npm@1.0.0'), 'complete');
  assert.equal(said.needs_network, false);

  assert.equal(existsSync(join(src, MARKER)), false, 'an install script of the fixture ran');
  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('a lock-less package beside a locked one is not installed', () => {
  const src = srcOf('npm');
  materialize('npm-nolock', join(src, 'tools', 'nolock'));
  const beforeRun = snapshot(src);
  const { doc } = makeOk(src);

  assert.equal(doc.components.length, 4);
  assert.equal(existsSync(join(src, 'tools', 'nolock', MARKER)), false, 'an install script of the fixture ran');
  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('a setup.py in the input is not executed', () => {
  // Left to itself the generator builds a Python project to list what it
  // installs, lock file or not, and that runs the project's setup.py. This
  // fixture's setup.py leaves a marker when it runs.
  const src = srcOf('uv');
  materialize('py-setup', src);
  const beforeRun = snapshot(src);
  const { doc } = makeOk(src);

  assert.equal(doc.components.length, 5);
  assert.equal(existsSync(join(src, MARKER)), false, 'setup.py of the fixture ran');
  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('pnpm: the devDependencies the generator leaves out are filled in from package.json', () => {
  const src = srcOf('pnpm');
  const beforeRun = snapshot(src);
  const { doc, said } = makeOk(src);

  assert.deepEqual(purls(doc), ['pkg:npm/debug@4.3.4', 'pkg:npm/ms@2.1.2', 'pkg:npm/once@1.4.0', 'pkg:npm/wrappy@1.0.2']);
  // package.json names two: debug (dependencies) and once (devDependencies).
  assert.deepEqual(direct(doc), ['pkg:npm/debug@4.3.4', 'pkg:npm/once@1.4.0']);
  assert.deepEqual(dependsOn(doc, 'pkg:npm/once@1.4.0'), ['pkg:npm/wrappy@1.0.2']);
  assert.equal(aggregateOf(doc, 'pkg:npm/fixture-pnpm@1.0.0'), 'complete');
  const row = packageRow(said, 'package.json');
  assert.deepEqual([row.written, row.direct, row.from_tool, row.filled, row.dropped], [2, 2, 1, 1, 0]);
  for (const component of doc.components) assert.deepEqual(locations(component), ['pnpm-lock.yaml']);

  assert.equal(existsSync(join(src, MARKER)), false, 'an install script of the fixture ran');
  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('uv: the direct dependencies the generator leaves out are filled in from pyproject.toml', () => {
  const src = srcOf('uv');
  const beforeRun = snapshot(src);
  const { doc, said } = makeOk(src);

  // uv.lock has five packages besides the project: requests and its four.
  assert.deepEqual(purls(doc).map((p) => p.replace(/@.*/, '')), [
    'pkg:pypi/certifi', 'pkg:pypi/charset-normalizer', 'pkg:pypi/idna', 'pkg:pypi/requests', 'pkg:pypi/urllib3',
  ]);
  // pyproject.toml names one.
  assert.deepEqual(direct(doc), ['pkg:pypi/requests@2.31.0']);
  assert.equal(dependsOn(doc, 'pkg:pypi/requests@2.31.0').length, 4);
  assert.deepEqual(ownRefs(doc), ['pkg:pypi/fixture-uv@1.0.0']);
  assert.equal(aggregateOf(doc, 'pkg:pypi/fixture-uv@1.0.0'), 'complete');
  const row = packageRow(said, 'pyproject.toml');
  assert.deepEqual([row.written, row.direct, row.from_tool, row.filled], [1, 1, 0, 1]);
  for (const component of doc.components) assert.deepEqual(locations(component), ['uv.lock']);

  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('cargo: direct ones as written in Cargo.toml, and the lock file\'s edges between versions of one crate', () => {
  const src = srcOf('cargo');
  const beforeRun = snapshot(src);
  const { doc, said } = makeOk(src);

  // Cargo.lock has eight packages besides the crate itself.
  assert.deepEqual(purls(doc), [
    'pkg:cargo/ahash@0.7.8', 'pkg:cargo/cc@1.0.99', 'pkg:cargo/crypto-common@0.1.6', 'pkg:cargo/digest@0.10.7', 'pkg:cargo/equivalent@1.0.1',
    'pkg:cargo/hashbrown@0.12.3', 'pkg:cargo/hashbrown@0.14.5', 'pkg:cargo/indexmap@2.2.6',
  ]);
  // Cargo.toml names four: digest, indexmap, hashbrown under another name
  // (dev-dependencies) and cc (build-dependencies).
  assert.deepEqual(direct(doc), ['pkg:cargo/cc@1.0.99', 'pkg:cargo/digest@0.10.7', 'pkg:cargo/hashbrown@0.12.3', 'pkg:cargo/indexmap@2.2.6']);
  assert.deepEqual(ownRefs(doc), ['pkg:cargo/fixture-cargo@0.1.0']);
  assert.equal(aggregateOf(doc, 'pkg:cargo/fixture-cargo@0.1.0'), 'complete');
  // indexmap uses the other hashbrown, exactly as the lock file says.
  assert.deepEqual(dependsOn(doc, 'pkg:cargo/indexmap@2.2.6'), ['pkg:cargo/equivalent@1.0.1', 'pkg:cargo/hashbrown@0.14.5']);
  // Each of the two hashbrown versions has its own dependencies; the
  // generator keeps one entry for the name, the lock file has both.
  assert.deepEqual(dependsOn(doc, 'pkg:cargo/hashbrown@0.12.3'), ['pkg:cargo/ahash@0.7.8']);
  assert.deepEqual(dependsOn(doc, 'pkg:cargo/hashbrown@0.14.5'), ['pkg:cargo/equivalent@1.0.1']);
  assert.ok(said.lock_edges.added > 0, 'the fixture no longer shows the gap this test is about');
  assert.equal(said.unreached, 0);
  for (const component of doc.components) assert.deepEqual(locations(component), ['Cargo.lock']);

  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('go: two modules, each with the direct requirements of its own go.mod; go only lists', (t) => {
  const src = srcOf('go');
  materialize('go-sub', join(src, 'sub'));
  const go = recordingGo(dirname(src));
  if (!go) return t.skip('no go on this machine');
  const beforeRun = snapshot(src);
  const { doc, said } = makeOk(src, FACTS, go.env);

  assert.deepEqual(purls(doc), [
    'pkg:golang/fixture.example/alpha@v1.2.0',
    'pkg:golang/fixture.example/beta@v0.3.0',
    'pkg:golang/fixture.example/solo@v1.0.0',
  ]);
  const root = 'pkg:golang/fixture.example/fixture-go';
  const sub = 'pkg:golang/fixture.example/fixture-go/sub';
  assert.deepEqual(ownRefs(doc), [root, sub]);
  // go.mod: alpha and solo, beta is "// indirect".
  assert.deepEqual(direct(doc, root), ['pkg:golang/fixture.example/alpha@v1.2.0', 'pkg:golang/fixture.example/solo@v1.0.0']);
  // sub/go.mod: beta, solo is "// indirect" there.
  assert.deepEqual(direct(doc, sub), ['pkg:golang/fixture.example/beta@v0.3.0']);
  assert.deepEqual(dependsOn(doc, 'pkg:golang/fixture.example/alpha@v1.2.0'), ['pkg:golang/fixture.example/beta@v0.3.0']);
  assert.equal(aggregateOf(doc, root), 'complete');
  assert.equal(aggregateOf(doc, sub), 'complete');
  assert.equal(said.needs_network, true);
  assert.equal(said.unreached, 0);
  const beta = doc.components.find((c) => c.purl === 'pkg:golang/fixture.example/beta@v0.3.0');
  assert.deepEqual(locations(beta), ['go.mod', 'sub/go.mod']);

  assertOnlyListing(go.calls());
  assert.ok(said.go_calls > 0, 'the guard saw no go call');
  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('the go guard lets listing through and refuses everything else', () => {
  const dir = fresh('guard');
  const log = join(dir, 'calls.log');
  const env = { PATH: '/usr/bin:/bin', SBOM_GO_REAL: '/bin/echo', SBOM_GO_LOG: log };
  const call = (...args) => spawnSync(goGuard, args, { encoding: 'utf8', env }).status;
  assert.equal(call('list', '-deps', '-json', './...'), 0);
  assert.equal(call('mod', 'graph'), 0);
  assert.equal(call('build', './...'), 97);
  assert.equal(call('run', '.'), 97);
  assert.equal(call('generate', './...'), 97);
  assert.equal(call('mod', 'download'), 97);
  assert.equal(call('list', '-export', './...'), 97);
  assert.equal(call('list', '-toolexec=/bin/sh', './...'), 97);
  const lines = readFileSync(log, 'utf8').trim().split('\n');
  assert.deepEqual(lines.filter((l) => !l.startsWith('REFUSED ')), ['list -deps -json ./...', 'mod graph']);
  assert.equal(lines.filter((l) => l.startsWith('REFUSED ')).length, 6);
});

test('several manifests give one file: the repository on top, its packages under it, dependencies outside', (t) => {
  const dir = fresh('mixed');
  const src = materialize('npm', join(dir, 'src'));
  materialize('go', join(src, 'service'));
  materialize('uv', join(src, 'tools', 'report'));
  materialize('cargo', join(src, 'native'));
  const go = recordingGo(dir);
  if (!go) return t.skip('no go on this machine');
  const beforeRun = snapshot(src);
  const { doc, said } = makeOk(src, FACTS, go.env);

  const kinds = [...new Set(doc.components.map((c) => c.purl.split('/')[0]))].sort();
  assert.deepEqual(kinds, ['pkg:cargo', 'pkg:golang', 'pkg:npm', 'pkg:pypi']);
  assert.equal(doc.components.length, 4 + 3 + 5 + 8);
  assert.deepEqual(said.manifests, ['native/Cargo.lock', 'package-lock.json', 'service/go.mod', 'tools/report/uv.lock']);
  assert.deepEqual(said.by_ecosystem, { cargo: 8, golang: 3, npm: 4, pypi: 5 });

  const own = doc.metadata.component.components;
  assert.deepEqual(own.map((c) => locations(c)[0]), ['native/Cargo.toml', 'service/go.mod', 'package.json', 'tools/report/pyproject.toml']);
  assert.deepEqual(dependsOn(doc, doc.metadata.component['bom-ref']), ownRefs(doc).sort());
  // No package of the repository is listed as a dependency.
  const refs = new Set(doc.components.map((c) => c['bom-ref']));
  for (const ref of ownRefs(doc)) assert.equal(refs.has(ref), false, `${ref} is among the dependencies`);
  assert.equal(direct(doc).length, 2 + 2 + 1 + 4);
  assert.equal(said.unreached, 0);
  assert.equal(said.without_location, 0);

  assertOnlyListing(go.calls());
  assert.equal(existsSync(join(src, MARKER)), false, 'an install script of the fixture ran');
  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('repository, commit and commit time sit in the standard places, and the file is valid CycloneDX', async () => {
  const src = srcOf('npm');
  const { doc, text } = makeOk(src);

  assert.equal(doc.bomFormat, 'CycloneDX');
  assert.ok(Number(doc.specVersion) >= 1.5, `specVersion ${doc.specVersion}`);
  const root = doc.metadata.component;
  assert.equal(root.type, 'application');
  assert.equal(root.name, REPO);
  assert.equal(root.version, COMMIT);
  assert.deepEqual(root.pedigree.commits, [{ uid: COMMIT, committer: { timestamp: COMMITTED_AT } }]);
  assert.match(doc.metadata.timestamp, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/);
  assert.match(JSON.stringify(doc.metadata.tools), /"name":"cdxgen","version":"\d+\.\d+\.\d+"/);
  for (const component of doc.components) {
    assert.ok(component.purl, 'a component has no purl');
    assert.deepEqual(locations(component), ['package-lock.json']);
  }
  assert.deepEqual(locations(root.components[0]), ['package.json', 'package-lock.json']);
  assert.equal(text.includes('quilt:'), false, 'a quilt: property is in the file');

  const { validateBom } = await import(pathToFileURL(join(pkgRoot, 'node_modules', '@cyclonedx', 'cdxgen', 'lib', 'validator', 'bomValidator.js')).href);
  assert.equal(validateBom(doc), true, 'the file does not pass the CycloneDX schema');
  // The check does look: a file with a broken composition fails it. (It
  // prints what is wrong; that is kept out of the test output.)
  const log = console.log;
  console.log = () => {};
  try {
    assert.equal(validateBom({ ...doc, compositions: [{ aggregate: 'no-such-word' }] }), false);
  } finally {
    console.log = log;
  }
});

test('two runs on the same input differ only in metadata.timestamp, and no machine path is in the file', (t) => {
  const cases = [{ name: 'npm', env: undefined }, { name: 'uv', env: undefined }, { name: 'cargo', env: undefined }];
  const dir = fresh('same');
  const go = recordingGo(dir);
  if (go) cases.push({ name: 'go', env: go.env });
  else t.diagnostic('no go on this machine: the Go fixture is not compared');

  for (const item of cases) {
    const src = materialize(item.name, join(dir, item.name, 'src'));
    const first = makeOk(src, FACTS, item.env);
    const second = makeOk(src, FACTS, item.env);
    const blank = (made) => {
      const lines = made.text.split('\n');
      const at = lines.filter((l) => /^ {4}"timestamp": /.test(l));
      assert.equal(at.length, 1, 'metadata.timestamp is not on one line of its own');
      return lines.filter((l) => l !== at[0]).join('\n');
    };
    assert.equal(blank(first), blank(second), `${item.name}: two runs differ`);
    assert.equal(first.doc.serialNumber, second.doc.serialNumber);
    assert.equal(first.text.includes(tmp), false, `${item.name}: the file names a folder of this machine`);
    assert.equal(first.text.includes(tmpdir()), false, `${item.name}: the file names a folder of this machine`);
    // Where this package is installed (its node_modules is what the generator runs from).
    assert.equal(first.text.includes(join(pkgRoot, 'node_modules')), false, `${item.name}: the file names a folder of this machine`);
  }
});

test('--out inside --src is refused, directly and through a symlink', () => {
  const src = srcOf('npm');
  const beforeRun = snapshot(src);

  const inside = make(['--src', src, '--out', join(src, 'sbom.cdx.json'), ...FACTS]);
  assert.equal(inside.code, 2);
  assert.match(inside.err, /inside --src/);

  const nested = make(['--src', src, '--out', join(src, 'new', 'folder', 'sbom.cdx.json'), ...FACTS]);
  assert.equal(nested.code, 2);

  const link = join(dirname(src), 'link-into-src');
  symlinkSync(src, link);
  const through = make(['--src', src, '--out', join(link, 'sbom.cdx.json'), ...FACTS]);
  assert.equal(through.code, 2);

  assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
});

test('a Gradle build file is named and marked unknown; the build tool is not run, lock file or not', () => {
  for (const name of ['gradle', 'gradle-locked']) {
    const src = srcOf(name);
    const beforeRun = snapshot(src);
    const { doc, said } = makeOk(src);
    assert.equal(doc.components.length, 0);
    assert.deepEqual(ownRefs(doc), ['maven:build.gradle']);
    assert.equal(aggregateOf(doc, 'maven:build.gradle'), 'unknown');
    assert.match(packageRow(said, 'build.gradle').reason, /build tool, which is not run/);
    assert.deepEqual(snapshot(src), beforeRun, 'the input changed');
  }

  // Next to a lock file that can be read: that one is complete, this one unknown.
  const mixed = materialize('npm', join(fresh('gradle-mixed'), 'src'));
  materialize('gradle', join(mixed, 'android'));
  const { doc } = makeOk(mixed);
  assert.equal(doc.components.length, 4);
  assert.equal(aggregateOf(doc, 'pkg:npm/fixture-npm@1.0.0'), 'complete');
  assert.equal(aggregateOf(doc, 'maven:android/build.gradle'), 'unknown');
  assert.deepEqual(direct(doc), ['pkg:npm/debug@4.3.4', 'pkg:npm/once@1.4.0']);
});

test('a written dependency the generator did not list makes its package unknown; no component is made up', () => {
  const src = srcOf('npm');
  const pkg = JSON.parse(readFileSync(join(src, 'package.json'), 'utf8'));
  pkg.dependencies['left-pad'] = '1.3.0';
  writeFileSync(join(src, 'package.json'), `${JSON.stringify(pkg, null, 2)}\n`);
  const { doc, said } = makeOk(src);

  assert.deepEqual(purls(doc), ['pkg:npm/debug@4.3.4', 'pkg:npm/ms@2.1.2', 'pkg:npm/once@1.4.0', 'pkg:npm/wrappy@1.0.2']);
  assert.equal(aggregateOf(doc, 'pkg:npm/fixture-npm@1.0.0'), 'unknown');
  assert.equal((doc.compositions.find((c) => c.aggregate === 'complete').dependencies || []).includes('pkg:npm/fixture-npm@1.0.0'), false);
  assert.deepEqual(packageRow(said, 'package.json').missing, ['left-pad']);
});

test('lock files whose direct dependencies are not worked out are unknown, with the generator\'s components kept', () => {
  const src = put(join(fresh('yarn'), 'src'), {
    'package.json': { name: 'fixture-yarn', version: '1.0.0', dependencies: { ms: '2.1.2' } },
    'yarn.lock': '# yarn lockfile v1\n\n\nms@2.1.2:\n  version "2.1.2"\n  resolved "https://registry.yarnpkg.com/ms/-/ms-2.1.2.tgz#d09d1f357b443f493382a8eb3ccd183872ae6009"\n  integrity sha512-sGkPx+VjMtmA6MX27oA4FBFELFCZZ4S4XqeGOXCv68tT+jb3vk/RyaKWP0PTKyWtmLSM0b+adUTEvbs1PEaH2w==\n',
  });
  const { doc } = makeOk(src);
  assert.deepEqual(purls(doc), ['pkg:npm/ms@2.1.2']);
  assert.deepEqual(ownRefs(doc), ['pkg:npm/fixture-yarn@1.0.0']);
  assert.equal(aggregateOf(doc, 'pkg:npm/fixture-yarn@1.0.0'), 'unknown');
});

test('Go modules end with exit code 4 unless the run says it has the network, and 3 without a go command', () => {
  const src = srcOf('go');
  const out = join(dirname(src), 'out.cdx.json');
  const env = { ...process.env };
  delete env.SBOM_NETWORK;
  const offline = make(['--src', src, '--out', out, ...FACTS], env);
  assert.equal(offline.code, 4);
  assert.match(offline.err, /needs the network/);
  assert.match(offline.err, /SBOM_NETWORK=on/);
  assert.equal(offline.out, '');
  assert.equal(existsSync(out), false);
  assert.equal(make(['--src', src, '--out', out, ...FACTS], { ...env, SBOM_NETWORK: 'off' }).code, 4);

  const empty = join(dirname(src), 'empty-path');
  mkdirSync(empty);
  const noGo = make(['--src', src, '--out', out, ...FACTS], { ...env, SBOM_NETWORK: 'on', PATH: empty });
  assert.equal(noGo.code, 3);
  assert.match(noGo.err, /go command is not on PATH/);
  assert.equal(existsSync(out), false);
});

test('the three facts come from the environment when the options do not give them, and nothing else is taken from it', () => {
  const src = srcOf('npm');
  const env = {
    PATH: process.env.PATH,
    SBOM_REPO: 'env-owner/env-repo',
    SBOM_COMMIT: 'fedcba9876543210fedcba9876543210fedcba98',
    SBOM_COMMITTED_AT: '2026-10-05T12:00:00Z',
    // Things a caller should never hand in; none may show up anywhere.
    GITHUB_TOKEN: SECRET,
    AWS_SECRET_ACCESS_KEY: SECRET,
    NPM_TOKEN: SECRET,
  };
  const made = makeOk(src, [], env);
  assert.equal(made.doc.metadata.component.name, 'env-owner/env-repo');
  assert.equal(made.doc.metadata.component.version, 'fedcba9876543210fedcba9876543210fedcba98');
  assert.equal(made.doc.metadata.component.pedigree.commits[0].committer.timestamp, '2026-10-05T12:00:00Z');
  for (const text of [made.text, made.stdout, made.stderr]) assert.equal(text.includes(SECRET), false, 'a value of the environment leaked');

  // The options win over the environment.
  assert.equal(makeOk(src, FACTS, env).doc.metadata.component.name, REPO);
});

test('arguments that cannot be used are refused with exit code 2', () => {
  const src = srcOf('npm');
  const out = join(dirname(src), 'out.cdx.json');
  const bare = { PATH: process.env.PATH };
  assert.equal(make(['--src', src], bare).code, 2);
  assert.equal(make(['--src', join(src, 'missing'), '--out', out, ...FACTS], bare).code, 2);
  assert.equal(make(['--src', src, '--out', out, '--name', 'no-slash', '--commit', COMMIT, '--committed-at', COMMITTED_AT], bare).code, 2);
  assert.equal(make(['--src', src, '--out', out, '--name', REPO, '--commit', 'HEAD', '--committed-at', COMMITTED_AT], bare).code, 2);
  assert.equal(make(['--src', src, '--out', out, '--name', REPO, '--commit', COMMIT.slice(0, 12), '--committed-at', COMMITTED_AT], bare).code, 2);
  assert.equal(make(['--src', src, '--out', out, '--name', REPO, '--commit', COMMIT, '--committed-at', 'yesterday'], bare).code, 2);
  // Nothing stands in for facts that are not given: there is no git to ask.
  assert.equal(make(['--src', src, '--out', out], bare).code, 2);
  assert.equal(make(['--src', src, '--out', out, ...FACTS, '--allow-build'], bare).code, 2);
  assert.equal(existsSync(out), false);

  const nothing = fresh('nothing');
  writeFileSync(join(nothing, 'README.md'), 'no manifests here\n');
  assert.equal(make(['--src', nothing, '--out', out, ...FACTS], bare).code, 1);
});

// --- The manifest reader on its own: shapes the fixtures above do not have.

function own(src) {
  return readOwnPackages(src, detectManifests(src));
}

test('manifests: npm workspaces, each member with its own direct dependencies and links between members', () => {
  const src = put(join(fresh('workspaces'), 'src'), {
    'package.json': { name: 'root', version: '1.0.0', workspaces: ['packages/*'], devDependencies: { ms: '2.1.2' } },
    'packages/a/package.json': { name: '@acme/a', version: '0.1.0', dependencies: { '@acme/b': '*', ms: '^3.0.0' } },
    'packages/b/package.json': { name: '@acme/b', version: '0.2.0', optionalDependencies: { gone: '1.0.0' } },
    'package-lock.json': {
      name: 'root', lockfileVersion: 3, packages: {
        '': { name: 'root', version: '1.0.0', workspaces: ['packages/*'] },
        'node_modules/@acme/a': { resolved: 'packages/a', link: true },
        'node_modules/@acme/b': { resolved: 'packages/b', link: true },
        'node_modules/ms': { version: '2.1.2' },
        'packages/a': { name: '@acme/a', version: '0.1.0' },
        'packages/a/node_modules/ms': { version: '3.0.0' },
        'packages/b': { name: '@acme/b', version: '0.2.0' },
      },
    },
  });
  const { packages } = own(src);
  assert.deepEqual(packages.map((p) => [p.manifest, p.name, p.version]), [
    ['package.json', 'root', '1.0.0'],
    ['packages/a/package.json', '@acme/a', '0.1.0'],
    ['packages/b/package.json', '@acme/b', '0.2.0'],
  ]);
  assert.deepEqual(packages[0].declared, [{ name: 'ms', candidates: [{ name: 'ms', version: '2.1.2' }] }]);
  assert.deepEqual(packages[1].declared, [
    { name: '@acme/b', own: 'packages/b/package.json' },
    { name: 'ms', candidates: [{ name: 'ms', version: '3.0.0' }] },
  ]);
  assert.deepEqual(packages[2].declared, [{ name: 'gone', missing: 'not in the lock file' }]);
});

test('manifests: pnpm importers, with a link to another importer and a package under another name', () => {
  const src = put(join(fresh('pnpm-ws'), 'src'), {
    'package.json': { name: 'root', version: '1.0.0', devDependencies: { ms: '2.1.2' } },
    'apps/web/package.json': { name: 'web', version: '0.1.0', dependencies: { lib: 'workspace:*', color: 'npm:chalk@5.3.0', react: '^18' } },
    'libs/lib/package.json': { name: 'lib', version: '0.1.0' },
    'pnpm-lock.yaml': [
      "lockfileVersion: '9.0'", 'importers:',
      '  .:', '    devDependencies:', '      ms:', '        specifier: 2.1.2', '        version: 2.1.2',
      '  apps/web:', '    dependencies:',
      '      color:', '        specifier: npm:chalk@5.3.0', '        version: chalk@5.3.0',
      '      lib:', '        specifier: workspace:*', '        version: link:../../libs/lib',
      '      react:', "        specifier: ^18", '        version: 18.3.1(scheduler@0.23.2)',
      '  libs/lib: {}', '',
    ].join('\n'),
  });
  const { packages } = own(src);
  assert.deepEqual(packages.map((p) => p.manifest), ['apps/web/package.json', 'libs/lib/package.json', 'package.json']);
  assert.deepEqual(packages[0].declared, [
    { name: 'color', candidates: [{ name: 'chalk', version: '5.3.0' }] },
    { name: 'lib', own: 'libs/lib/package.json' },
    { name: 'react', candidates: [{ name: 'react', version: '18.3.1' }] },
  ]);
  assert.deepEqual(packages[2].declared, [{ name: 'ms', candidates: [{ name: 'ms', version: '2.1.2' }] }]);
});

test('manifests: go.mod with a module replaced by a folder of the repository, and one replaced by another module', () => {
  const src = put(join(fresh('go-replace'), 'src'), {
    'go.mod': 'module example.test/app\n\ngo 1.22\n\nrequire example.test/dep v1.0.0\n',
    'tool/go.mod': [
      'module example.test/app/tool', '', 'go 1.22', '',
      'require (', '\texample.test/app v0.0.0', '\texample.test/old v1.1.0', '\texample.test/far v0.9.0 // indirect', ')', '',
      'replace example.test/app => ../', 'replace example.test/old v1.1.0 => example.test/fork v1.1.1', '',
    ].join('\n'),
  });
  const { packages } = own(src);
  assert.deepEqual(packages.map((p) => [p.manifest, p.name, p.foldAnyVersion]), [
    ['go.mod', 'example.test/app', true],
    ['tool/go.mod', 'example.test/app/tool', false],
  ]);
  assert.deepEqual(packages[0].declared, [{ name: 'example.test/dep', candidates: [{ name: 'example.test/dep', version: 'v1.0.0' }] }]);
  assert.deepEqual(packages[1].listed.map((l) => l.name), ['example.test/old', 'example.test/far']);
  assert.deepEqual(packages[1].declared, [
    { name: 'example.test/app', own: 'go.mod' },
    { name: 'example.test/old', candidates: [
      { name: 'example.test/fork', version: 'v1.1.1' },
      { name: 'example.test/old', version: 'v1.1.1' },
      { name: 'example.test/old', version: 'v1.1.0' },
    ] },
  ]);
});

test('manifests: a manifest that is a symbolic link is not read', () => {
  const dir = fresh('link');
  const outside = join(dir, 'outside.json');
  writeFileSync(outside, JSON.stringify({ name: 'outside-secret', version: '9.9.9', dependencies: { ms: '2.1.2' } }));
  const src = put(join(dir, 'src'), {
    'package-lock.json': { name: 'x', lockfileVersion: 3, packages: { '': { name: 'x' }, 'node_modules/ms': { version: '2.1.2' } } },
  });
  symlinkSync(outside, join(src, 'package.json'));
  const { packages } = own(src);
  assert.equal(packages.length, 1);
  assert.equal(packages[0].declared, null);
  assert.notEqual(packages[0].name, 'outside-secret');
});

// --- The graph step on its own, on a hand-made generator document.

const lib = (purl, files) => ({
  type: 'library', 'bom-ref': purl, purl, name: purl,
  evidence: { identity: [{ field: 'purl', methods: files.map((value) => ({ technique: 'manifest-analysis', value })) }] },
});

test('graph: a module of the repository listed as a dependency is folded into its package', () => {
  const raw = {
    bomFormat: 'CycloneDX', specVersion: '1.7',
    metadata: { component: { 'bom-ref': 'pkg:golang/example.test/app', purl: 'pkg:golang/example.test/app', name: 'example.test/app' } },
    components: [
      lib('pkg:golang/example.test/app@v0.0.0', ['tool/go.mod']),
      lib('pkg:golang/example.test/dep@v1.0.0', ['go.mod', 'tool/go.mod']),
      lib('pkg:golang/example.test/fork@v1.1.1', ['tool/go.mod']),
    ],
    dependencies: [
      { ref: 'pkg:golang/example.test/app', dependsOn: ['pkg:golang/example.test/dep@v1.0.0'] },
      { ref: 'pkg:golang/example.test/app@v0.0.0', dependsOn: ['pkg:golang/example.test/dep@v1.0.0'] },
    ],
  };
  const packages = [
    { ecosystem: 'golang', name: 'example.test/app', version: '', manifest: 'go.mod', lock: 'go.mod', foldAnyVersion: true,
      declared: [{ name: 'example.test/dep', candidates: [{ name: 'example.test/dep', version: 'v1.0.0' }] }] },
    { ecosystem: 'golang', name: 'example.test/app/tool', version: '', manifest: 'tool/go.mod', lock: 'tool/go.mod', foldAnyVersion: false,
      declared: [
        { name: 'example.test/app', own: 'go.mod' },
        { name: 'example.test/old', candidates: [{ name: 'example.test/fork', version: 'v1.1.1' }, { name: 'example.test/old', version: 'v1.1.0' }] },
      ] },
  ];
  const { doc, unreached } = toStandard(raw, { repo: REPO, commit: COMMIT, committedAt: COMMITTED_AT }, { packages, lockGraphs: [] }, ['go.mod', 'tool/go.mod']);

  assert.deepEqual(purls(doc), ['pkg:golang/example.test/dep@v1.0.0', 'pkg:golang/example.test/fork@v1.1.1']);
  assert.deepEqual(ownRefs(doc), ['pkg:golang/example.test/app', 'pkg:golang/example.test/app/tool']);
  assert.deepEqual(dependsOn(doc, 'pkg:golang/example.test/app/tool').sort(), ['pkg:golang/example.test/app', 'pkg:golang/example.test/fork@v1.1.1']);
  assert.deepEqual(direct(doc, 'pkg:golang/example.test/app/tool'), ['pkg:golang/example.test/fork@v1.1.1']);
  assert.equal(doc.dependencies.some((d) => d.ref === 'pkg:golang/example.test/app@v0.0.0'), false);
  assert.equal(unreached, 0);
});

test('graph: a package only the generator named, and one whose manifest is not read, are unknown and keep the generator\'s edges', () => {
  const raw = {
    bomFormat: 'CycloneDX', specVersion: '1.7',
    metadata: { component: { 'bom-ref': 'pkg:npm/mystery@1.0.0', purl: 'pkg:npm/mystery@1.0.0', name: 'mystery' } },
    components: [lib('pkg:npm/ms@2.1.2', ['yarn.lock']), lib('pkg:npm/once@1.4.0', ['web/yarn.lock'])],
    dependencies: [
      { ref: 'pkg:npm/mystery@1.0.0', dependsOn: ['pkg:npm/ms@2.1.2'] },
      { ref: 'pkg:npm/web@0.1.0', dependsOn: ['pkg:npm/once@1.4.0'] },
    ],
  };
  const packages = [
    { ecosystem: 'npm', name: 'web', version: '0.1.0', manifest: 'web/package.json', lock: 'web/yarn.lock', declared: null, reason: 'not worked out' },
  ];
  const { doc, report } = toStandard(raw, { repo: REPO, commit: COMMIT, committedAt: COMMITTED_AT }, { packages, lockGraphs: [] }, ['yarn.lock', 'web/yarn.lock']);

  assert.deepEqual(ownRefs(doc), ['pkg:npm/web@0.1.0', 'pkg:npm/mystery@1.0.0']);
  // A top entry with nothing from outside under it is the generator's own
  // invention (it names one after the folder) and is left out.
  const hollow = { ...raw, metadata: { component: { 'bom-ref': 'pkg:pypi/src', purl: 'pkg:pypi/src', name: 'src', components: [raw.metadata.component] } } };
  const again = toStandard(hollow, { repo: REPO, commit: COMMIT, committedAt: COMMITTED_AT }, { packages, lockGraphs: [] }, ['yarn.lock', 'web/yarn.lock']);
  assert.deepEqual(ownRefs(again.doc), ['pkg:npm/web@0.1.0', 'pkg:npm/mystery@1.0.0']);
  assert.deepEqual(doc.compositions, [
    { aggregate: 'complete', dependencies: [`${REPO}@${COMMIT}`] },
    { aggregate: 'unknown', dependencies: ['pkg:npm/web@0.1.0', 'pkg:npm/mystery@1.0.0'] },
  ]);
  assert.deepEqual(dependsOn(doc, 'pkg:npm/mystery@1.0.0'), ['pkg:npm/ms@2.1.2']);
  assert.deepEqual(report.map((r) => r.state), ['unknown', 'unknown']);
  assert.equal(doc.components.length, 2);
});
