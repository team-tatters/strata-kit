#!/usr/bin/env node
// Make one CycloneDX SBOM file from the content of one commit. The input is
// only read: nothing is installed, and none of its scripts or code runs.
import { run } from '../lib/make-run.mjs';

process.exitCode = run(process.argv.slice(2), process.env, {
  stdout: (line) => process.stdout.write(line + '\n'),
  stderr: (line) => process.stderr.write(line + '\n'),
});
