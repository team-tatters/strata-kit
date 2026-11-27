// Find the dependency manifests in the input by file name only. Nothing is
// parsed here: the names decide which project types the generator is asked
// for, whether the go command is needed, and which packages can only be
// named, not read (a build file whose dependencies only its build tool knows).
import { readdirSync } from 'node:fs';
import { join } from 'node:path';

// Files the generator reads as they are, and the cdxgen project type each
// one belongs to.
const READABLE = {
  'package-lock.json': 'js',
  'npm-shrinkwrap.json': 'js',
  'pnpm-lock.yaml': 'js',
  'yarn.lock': 'js',
  'go.mod': 'go',
  'uv.lock': 'python',
  'poetry.lock': 'python',
  'pdm.lock': 'python',
  'Cargo.lock': 'rust',
};

// Build files: the build tool is never run here, so the packages they
// describe are named and marked as not read.
const BUILD_FILES = new Set(['build.gradle', 'build.gradle.kts', 'pom.xml']);

// Manifests a person writes that are found by walking rather than by sitting
// next to a lock file (a Cargo workspace keeps one lock for many of them).
const WRITTEN = new Set(['Cargo.toml']);

// The generator never looks inside these, so neither do we.
const SKIP_DIRS = new Set(['node_modules']);

// Symbolic links are neither followed nor read: `isFile` and `isDirectory`
// are false for them here.
export function detectManifests(srcDir) {
  const readable = [];
  const buildFiles = [];
  const written = [];
  const walk = (rel) => {
    let entries;
    try {
      entries = readdirSync(join(srcDir, rel), { withFileTypes: true });
    } catch (err) {
      return;
    }
    entries.sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
    for (const entry of entries) {
      const path = rel === '' ? entry.name : `${rel}/${entry.name}`;
      if (entry.isDirectory()) {
        if (entry.name.startsWith('.') || SKIP_DIRS.has(entry.name)) continue;
        walk(path);
      } else if (entry.isFile()) {
        if (READABLE[entry.name]) readable.push({ path, type: READABLE[entry.name] });
        else if (BUILD_FILES.has(entry.name)) buildFiles.push({ path });
        else if (WRITTEN.has(entry.name)) written.push({ path });
      }
    }
  };
  walk('');
  return { readable, buildFiles, written };
}

export function typesOf(manifests) {
  return [...new Set(manifests.map((m) => m.type))].sort();
}
