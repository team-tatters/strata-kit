// The three facts the caller hands in: which repository, which commit, when it
// was committed. The input folder is the content of one commit and has no
// .git, so nothing here asks git anything; the values are only checked.
export const REPO_SHAPE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
export const COMMIT_SHAPE = /^[0-9a-f]{40}([0-9a-f]{24})?$/;
export const RFC3339_SHAPE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$/;

// Names of the environment variables the image reads. None is a credential.
export const ENV = {
  repo: 'SBOM_REPO',
  commit: 'SBOM_COMMIT',
  committedAt: 'SBOM_COMMITTED_AT',
  network: 'SBOM_NETWORK',
};

// Returns { repo, commit, committedAt } or { problem }.
export function readFacts(opts, env) {
  const repo = opts.name !== undefined ? opts.name : env[ENV.repo];
  if (!repo || !REPO_SHAPE.test(repo) || repo.split('/').some((p) => p === '.' || p === '..')) {
    return { problem: `the repository name is not given in the form owner/repo; set ${ENV.repo} or --name` };
  }
  const commit = opts.commit !== undefined ? opts.commit : env[ENV.commit];
  if (!commit || !COMMIT_SHAPE.test(commit)) {
    return { problem: `the commit is not given as a full lowercase hash; set ${ENV.commit} or --commit` };
  }
  const committedAt = opts.committedAt !== undefined ? opts.committedAt : env[ENV.committedAt];
  if (!committedAt || !RFC3339_SHAPE.test(committedAt)) {
    return { problem: `the commit time is not given as RFC 3339; set ${ENV.committedAt} or --committed-at` };
  }
  return { repo, commit, committedAt };
}
