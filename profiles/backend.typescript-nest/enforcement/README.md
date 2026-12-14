# Structure check — backend.typescript-nest

`tools/install_checks.py <project> --profile backend.typescript-nest --apply` writes two files:

- `tools/strata/nestcheck.py` — the check, Python 3 standard library only.
- `test/strata-structure.spec.ts` — one Jest test that runs it, so `npm test` fails while a violation is left.

What it reports, and why each rule is in the convention:

| Rule | What it catches |
|---|---|
| `not_injectable` | a provider file (repository, service, coordinator, composite service, listener, task) whose class has no `@Injectable()` |
| `built_by_hand` | `new SomeService(...)` outside a module file — the container builds providers; an entry point that hands parts to outside callers gets them with `NestFactory.createApplicationContext(<Module>)` and `context.get(...)` |
| `cross_domain_data` | one domain importing another domain's `data/` folder |
| `route_data` | a controller importing a `data/` folder |
| `kit_imports_app` | `src/kit` importing a domain or the platform |

The first two rules apply only when `package.json` names `@nestjs/core`. A project with Nest whose tests live elsewhere
sets `--set TEST_DIR=<folder> --set ROOT_FROM_TEST=<path from that folder to the project root>`.
