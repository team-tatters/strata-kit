// make: the content of one commit in, one CycloneDX JSON file out. The input
// is only read; the generator works in a private folder that is removed
// afterwards.
import { existsSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join, relative, resolve, sep } from 'node:path';

import { detectManifests, typesOf } from './make-detect.mjs';
import { ENV, readFacts } from './make-facts.mjs';
import { parsePurl, toStandard } from './make-graph.mjs';
import { readOwnPackages } from './make-manifests.mjs';
import { normalize, scrub } from './make-normalize.mjs';
import { findGo, runTool, toolInfo } from './make-tool.mjs';

export const EXIT_OK = 0;
export const EXIT_FAILED = 1;
export const EXIT_USAGE = 2;
export const EXIT_NEEDS_TOOL = 3;
export const EXIT_NEEDS_NETWORK = 4;

const USAGE = `usage: node bin/make.mjs --src <folder> --out <file>
         [--name <owner/repo>] [--commit <sha>] [--committed-at <RFC3339>]

Reads the content of one commit from --src and writes one CycloneDX JSON file.
--src is never written to; --out must be outside it. The folder has no .git:
the repository name, the commit and its time come from the options or from
${ENV.repo}, ${ENV.commit}, ${ENV.committedAt}.
Go modules can only be listed with network access; say ${ENV.network}=on when
the run has it. Without it such an input ends with exit code 4.
On success one line of JSON on stdout says what was made.
exit codes: 0 made · 1 failed · 2 refused (arguments, --out inside --src)
            3 the go command is needed and is not there
            4 the input has Go modules and ${ENV.network} is not "on"`;

class Stop extends Error {
  constructor(exitCode, message) {
    super(message);
    this.exitCode = exitCode;
  }
}

function parseArgs(argv) {
  const opts = { help: false };
  const names = { '--src': 'src', '--out': 'out', '--name': 'name', '--commit': 'commit', '--committed-at': 'committedAt' };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') opts.help = true;
    else if (names[arg]) {
      if (i + 1 >= argv.length) throw new Stop(EXIT_USAGE, `${arg} needs a value`);
      opts[names[arg]] = argv[i + 1];
      i += 1;
    } else throw new Stop(EXIT_USAGE, `unknown argument ${arg}`);
  }
  return opts;
}

// The real path of something that may not exist yet: the nearest existing
// parent is resolved (through symlinks) and the rest is appended.
function realTarget(path) {
  let head = resolve(path);
  const tail = [];
  while (!existsSync(head)) {
    const parent = dirname(head);
    if (parent === head) break;
    tail.unshift(basename(head));
    head = parent;
  }
  return join(realpathSync(head), ...tail);
}

function isInside(child, parent) {
  return child === parent || child.startsWith(parent.endsWith(sep) ? parent : parent + sep);
}

function tail(text, lines) {
  return text.trimEnd().split('\n').slice(-lines).join('\n');
}

function countBy(list, keyOf) {
  const out = {};
  for (const item of list) {
    const key = keyOf(item);
    out[key] = (out[key] || 0) + 1;
  }
  return Object.fromEntries(Object.entries(out).sort());
}

function make(argv, env, io) {
  const opts = parseArgs(argv);
  if (opts.help) {
    io.stdout(USAGE);
    return EXIT_OK;
  }
  if (!opts.src || !opts.out) throw new Stop(EXIT_USAGE, `--src and --out are required\n${USAGE}`);

  let srcDir;
  try {
    srcDir = realpathSync(resolve(opts.src));
  } catch (err) {
    throw new Stop(EXIT_USAGE, '--src is not a folder that exists');
  }
  if (!statSync(srcDir).isDirectory()) throw new Stop(EXIT_USAGE, '--src is not a folder');

  const outFile = realTarget(opts.out);
  if (isInside(outFile, srcDir)) {
    throw new Stop(EXIT_USAGE, '--out is inside --src; nothing is written there. Choose a path outside it');
  }
  const tmpRoot = realpathSync(tmpdir());
  if (isInside(tmpRoot, srcDir)) {
    throw new Stop(EXIT_USAGE, 'the temporary folder (TMPDIR) is inside --src; nothing is written there');
  }

  const facts = readFacts(opts, env);
  if (facts.problem) throw new Stop(EXIT_USAGE, facts.problem);

  const tool = toolInfo();
  if (!tool) throw new Stop(EXIT_FAILED, 'the generator is not installed; run `npm ci` in this folder first');

  const found = detectManifests(srcDir);
  if (found.readable.length === 0 && found.buildFiles.length === 0) {
    throw new Stop(EXIT_FAILED, 'no dependency manifest was found in --src (lock files, go.mod, build files)');
  }
  const types = typesOf(found.readable);
  const needsNetwork = types.includes('go');
  if (needsNetwork && env[ENV.network] !== 'on') {
    throw new Stop(
      EXIT_NEEDS_NETWORK,
      `this input has Go modules (${found.readable.filter((m) => m.type === 'go').map((m) => m.path).join(', ')}): ` +
        `they are listed by fetching modules, which needs the network. Nothing was made. Run again with network access and ${ENV.network}=on.`,
    );
  }
  const own = readOwnPackages(srcDir, found);
  const manifests = found.readable.map((m) => m.path).sort();

  const workDir = mkdtempSync(join(tmpRoot, 'sbom-make-'));
  try {
    let raw;
    let goCalls = [];
    if (found.readable.length === 0) {
      // Only build files: there is nothing the generator may read, so the
      // document holds the packages by name and no component.
      raw = { bomFormat: 'CycloneDX', specVersion: '1.7', version: 1, metadata: {}, components: [], dependencies: [] };
    } else {
      let goBin;
      if (needsNetwork) {
        goBin = findGo(env, workDir);
        if (!goBin) {
          throw new Stop(EXIT_NEEDS_TOOL, 'this input has Go modules, and the go command is not on PATH. Nothing was installed or run.');
        }
      }
      const ran = runTool(tool, { srcDir, workDir, types, goBin, env });
      if (!ran.ok) throw new Stop(EXIT_FAILED, `the generator failed:\n${tail(ran.log, 40)}`);
      goCalls = ran.goCalls;
      // Longest first, so that the work folder is not half-replaced when it
      // happens to sit under another prefix.
      const prefixes = [[workDir, 'work'], [srcDir, '']].sort((a, b) => b[0].length - a[0].length);
      raw = scrub(JSON.parse(readFileSync(ran.rawFile, 'utf8')), prefixes, relative(workDir, srcDir).split(sep).join('/'));
    }

    const built = toStandard(raw, facts, own, manifests);
    const generatedAt = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
    const doc = normalize(built.doc, generatedAt);

    mkdirSync(dirname(outFile), { recursive: true });
    const partFile = `${outFile}.part`;
    writeFileSync(partFile, `${JSON.stringify(doc, null, 2)}\n`);
    renameSync(partFile, outFile);

    io.stdout(JSON.stringify({
      made: outFile,
      repo: facts.repo,
      commit: facts.commit,
      committed_at: facts.committedAt,
      generated_at: generatedAt,
      generator: `${tool.name}@${tool.version}`,
      needs_network: needsNetwork,
      components: doc.components.length,
      by_ecosystem: countBy(doc.components, (c) => (parsePurl(c.purl) || { type: 'none' }).type),
      manifests,
      packages: built.report,
      lock_edges: built.lockEdges,
      unreached: built.unreached,
      without_location: built.unplaced,
      locations_filled: built.locationsFilled,
      go_calls: goCalls.length,
    }));
    return EXIT_OK;
  } finally {
    rmSync(workDir, { recursive: true, force: true });
  }
}

export function run(argv, env, io) {
  try {
    return make(argv, env, io);
  } catch (err) {
    if (err instanceof Stop) {
      io.stderr(`make: ${err.message}`);
      return err.exitCode;
    }
    io.stderr(`make: ${err && err.message ? err.message : String(err)}`);
    return EXIT_FAILED;
  }
}
