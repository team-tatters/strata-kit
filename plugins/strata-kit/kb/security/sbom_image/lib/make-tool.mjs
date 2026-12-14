// Run the SBOM generator (cdxgen) so that it can read the input and nothing
// else: Node's permission model lets it write only into a private work
// folder, and it gets no child processes unless the input has Go modules, in
// which case the go command alone is allowed, behind a guard that lets it
// list and nothing more.
import { spawnSync } from 'node:child_process';
import { accessSync, constants, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { delimiter, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const pkgRoot = join(dirname(fileURLToPath(import.meta.url)), '..');
const toolRoot = join(pkgRoot, 'node_modules', '@cyclonedx', 'cdxgen');
const guardDir = join(pkgRoot, 'libexec');

// A name no command has: with this allowlist the generator refuses every
// external command by itself, before Node's permission model has to.
const NO_COMMAND = 'sbom-make-no-command';

// Where Go modules are fetched from. Neither is a credential, and a value
// with a user name or password in it is not handed on.
const PASS_THROUGH = ['GOPROXY', 'GOSUMDB'];

export function toolInfo() {
  let meta;
  try {
    meta = JSON.parse(readFileSync(join(toolRoot, 'package.json'), 'utf8'));
  } catch (err) {
    return undefined;
  }
  const bin = typeof meta.bin === 'string' ? meta.bin : meta.bin && meta.bin.cdxgen;
  if (!bin) return undefined;
  return { name: meta.name, version: meta.version, bin: join(toolRoot, bin) };
}

function permissionFlag() {
  const flags = process.allowedNodeEnvironmentFlags;
  if (flags.has('--permission')) return '--permission';
  if (flags.has('--experimental-permission')) return '--experimental-permission';
  return undefined;
}

function findOnPath(name, pathValue) {
  for (const dir of String(pathValue || '').split(delimiter)) {
    if (dir === '') continue;
    const candidate = join(dir, name);
    try {
      accessSync(candidate, constants.X_OK);
      if (statSync(candidate).isFile()) return candidate;
    } catch (err) {
      // not here
    }
  }
  return undefined;
}

// The real go binary, not a version manager's shim: the generator runs with
// an emptied environment and a private HOME, where a shim cannot find itself.
// Asked from the work folder, so no go.mod of the input is in play.
export function findGo(env, workDir) {
  const found = findOnPath('go', env.PATH);
  if (!found) return undefined;
  const result = spawnSync(found, ['env', 'GOROOT'], {
    cwd: workDir,
    encoding: 'utf8',
    env: { ...env, GOTOOLCHAIN: 'local', GOFLAGS: '' },
  });
  if (result.error || result.status !== 0) return undefined;
  const bin = join(result.stdout.trim(), 'bin', 'go');
  return existsSync(bin) ? bin : undefined;
}

function carriesLogin(value) {
  return /\/\/[^/@\s,|]*@/.test(String(value));
}

// opts: srcDir, workDir, types, goBin (undefined when the input has no Go
// modules), env. Returns { ok, rawFile, log, goCalls }.
export function runTool(tool, opts) {
  const flag = permissionFlag();
  if (!flag) {
    return { ok: false, log: 'this Node has no permission model (--permission); refusing to run the generator without it' };
  }
  const home = join(opts.workDir, 'home');
  mkdirSync(home, { recursive: true });
  const rawFile = join(opts.workDir, 'raw.cdx.json');
  const goLog = join(opts.workDir, 'go-calls.log');

  const childEnv = {
    PATH: '/usr/bin:/bin',
    HOME: home,
    XDG_CONFIG_HOME: join(home, '.config'),
    XDG_CACHE_HOME: join(home, '.cache'),
    TMPDIR: opts.workDir,
    CDXGEN_TEMP_DIR: opts.workDir,
    CDXGEN_ALLOWED_COMMANDS: NO_COMMAND,
  };
  const nodeArgs = [flag, '--allow-fs-read=*', `--allow-fs-write=${opts.workDir}/*`];

  if (opts.goBin) {
    const goDir = join(opts.workDir, 'go');
    writeFileSync(goLog, '');
    Object.assign(childEnv, {
      // The guard is the only `go` the generator can find.
      PATH: `${guardDir}:/usr/bin:/bin`,
      SBOM_GO_REAL: opts.goBin,
      SBOM_GO_LOG: goLog,
      CDXGEN_ALLOWED_COMMANDS: 'go',
      // Everything go writes lands in the work folder; the input's go.mod
      // and go.sum are read as they are.
      GOPATH: join(goDir, 'path'),
      GOMODCACHE: join(goDir, 'mod'),
      GOCACHE: join(goDir, 'cache'),
      GOFLAGS: '-mod=readonly -modcacherw',
      GOENV: 'off',
      GOWORK: 'off',
      // Never fetch another toolchain, never touch a C compiler.
      GOTOOLCHAIN: 'local',
      CGO_ENABLED: '0',
      // One fixed target, so that every machine lists the same modules.
      GOOS: 'linux',
      GOARCH: 'amd64',
    });
    for (const name of PASS_THROUGH) {
      if (opts.env[name] !== undefined && !carriesLogin(opts.env[name])) childEnv[name] = opts.env[name];
    }
    nodeArgs.push('--allow-child-process');
  }

  const args = [...nodeArgs, tool.bin, '--no-install-deps', '--fail-on-error'];
  for (const type of opts.types) args.push('-t', type);
  args.push('-o', rawFile, opts.srcDir);

  const result = spawnSync(process.execPath, args, {
    cwd: opts.workDir,
    env: childEnv,
    encoding: 'utf8',
    maxBuffer: 256 * 1024 * 1024,
  });
  const log = `${result.stdout || ''}${result.stderr || ''}`;
  const goCalls = opts.goBin && existsSync(goLog) ? readFileSync(goLog, 'utf8').split('\n').filter((l) => l !== '') : [];
  const refused = goCalls.filter((l) => l.startsWith('REFUSED '));
  if (refused.length > 0) {
    return { ok: false, goCalls, log: `the generator asked go for more than a listing, which is refused:\n${refused.join('\n')}` };
  }
  if (result.error) return { ok: false, goCalls, log: `${log}\n${result.error.message}` };
  if (result.status !== 0) return { ok: false, goCalls, log };
  if (!existsSync(rawFile)) return { ok: false, goCalls, log: `${log}\nthe generator wrote no file` };
  return { ok: true, rawFile, log, goCalls };
}
