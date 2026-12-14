---
title: "8. Verify"
sidebar: { order: 8 }
status: ready   # draft | ready — only ready pages are published
translated_from: 214c6a448fe3
---

# 8. Verify

## What you will do in this lesson

In lesson 7 the check passed with `exit=0`. That alone is not a reason to say "done". In this lesson you watch the `strata.verify` skill answer "is it done?" with evidence. It checks two things.

- **Is the evidence still valid?** It keeps the check's result as an **evidence file** and compares it against the files to see whether they have changed since.
- **Does every changed file have a spec that owns it?** It runs the **coverage gate** (a check that matches changed files with the specs that own them). One file turns out to have no owning spec, and a spec is written to fill the gap.

By the end you can read what evidence an agent's "done" report is made of.

## Try it

```text
> Is it done?
```

Before answering "done", the agent goes to `strata.verify`. First it reruns lesson 7's check through the **recorder** (`verify_evidence.py record`). The recorder runs the command as it is and writes the exit code, the tail of the output and the content hashes of the touched files (fingerprints computed from the file contents) to `.strata/local/verify/<session>.yaml`. Then `check` sees whether that evidence still matches the files.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" record \
    --files docs/refund.md tests/check_refund_doc.py -- python3 tests/check_refund_doc.py
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" check
```

Next it checks that every changed file has an owning spec. The gate reads the vault's search index, so the index is rebuilt first.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" build-index --project shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage-gate --project-dir .
```

## What you should see

### Evidence

This is the output of `record`. The first line is the evidence file's location and exit code; below it is the check's own output.

```text
evidence: ~/workspace/shop-docs/.strata/local/verify/session-2026-12-07-refund-policy.yaml (exit 0)
ok   AC1 질문 제목 다섯 개 이상
…
5/5 통과
```

The output of `check` is one line.

```text
passed · fresh · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`passed · fresh` means the check passed and the files have not changed since it was recorded. As an experiment, append a line to the end of `docs/refund.md` and run `check` again: the evidence is reported as out of date (exit code 1).

```text
passed · stale: docs/refund.md · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

After `stale` comes the file that changed. Delete the appended line and the content hash matches the record again, so it is `fresh` again. If you really changed the file, rerun the check with `record`. Whether evidence is out of date is judged by content, not by commits — committing alone does not make it stale; changing the content does.

### Coverage gate — first run

This is the end of the index build ("검증: 경고 0 / 에러 0", check: 0 warnings / 0 errors). 0 errors is what matters.

```text
  검증: 경고 0 / 에러 0
```

This is the gate's first result. Look at the "새 명세 필요" (new spec needed) line: among the sources changed today, `tests/check_refund_doc.py` has no spec that owns it. The "no owning spec" item noted in lesson 5's list of differences surfaces here. `WARN[advisory]` is a grade that only informs and does not stop work ([Checks and grades](../../concepts/grades-and-checks.md)).

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  새 명세 필요 — tests/check_refund_doc.py 1
  변경 파일 21 · 소유 명세 0 · 미소유 소스 1 · 유도 노드 0
  WARN[advisory]: 미소유 표면 1건 (소유 명세 없음): tests/check_refund_doc.py — 명세 생성 또는 covers 확장
```

### Write the owning spec

With the `strata.kb-update` skill the agent writes an **[as-built spec](../../glossary.md)** (a knowledge document describing what has actually been built) into the vault. The `covers` field in its front matter is the paths this spec owns. `tests/` has to be there for the gate to find the owner of the file above.

```yaml
---
title: "환불 안내 문서"
type: specification
project: shop-docs
status: active
nodes: ["refund"]
created: 2026-12-07
sources:
  - "planning/refund-2026-12/spec.md (바라는 명세)"
  - "[[DEC-2026-12-07-01]]"
  - "오더 2026.12.07-01 (tasks/2026.12.07/01-refund-faq/)"
covers:
  paths: ["docs/", "tests/"]
---
```

The file is `projects/shop-docs/knowledge-base/domain/refund-guide.md`, and its body is a table of each question's answer and grounds (the decision and the PRD rules). On the planning side, the `implementation` block of `prd.md` and `spec.md` is changed to `status: implemented`, `spec: knowledge-base/domain/refund-guide.md`, stating that the plan was implemented through this spec. Then the index is rebuilt and the gate rerun. This time it should show "명세 없는 변경 코드 0" (0 changed code without a spec).

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
```

The remaining warning means "write the topic node `refund` into this session's handoff"; the handoff fills it in lesson 9. You can also ask directly who owns each file. Both files are owned by the spec just written.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage resolve docs/refund.md tests/check_refund_doc.py
docs/refund.md
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:docs/]  updated=2026-12-07
tests/check_refund_doc.py
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:tests/]  updated=2026-12-07
```

### The agent's answer

The agent shows each item it checked with the command and result behind it, and ends the answer with a verdict on whether work can go on (go). The table reads: acceptance criteria verified by the evidence check, owning spec verified by the gate, decision record commits verified; the remaining item — a fresh-context review of the planning bundle — is left in the handoff as in progress.

```text
| 항목 | 증거 | 상태 |
| AC1–AC5 | verify_evidence check: passed · fresh · python3 tests/check_refund_doc.py | 검증됨 |
| 바뀐 파일의 소유 명세 | coverage-gate: 명세 없는 변경 코드 0 | 검증됨 |
| 결정 레코드 커밋 | decision check-uncommitted: 미커밋 없음 | 검증됨 |
진행 가능(go). 남은 것: 기획 묶음의 새 컨텍스트 검사 — 핸드오프에 진행 중으로 남깁니다.
```

Check: you are done when `check` shows `passed · fresh`, the gate shows "명세 없는 변경 코드 0", and the agent's answer ends with a table of evidence and a go / no-go verdict.

## What happened

- **Evidence is recorded when the check runs and compared when the claim is made.** "It passed earlier" becomes false if files changed after that. `check` catches that change through content hashes. The evidence file is read by the same session after [compaction](../../glossary.md) (the app shortening a long conversation) and by the next session.
- **Evidence has to be a committed test.** A command run once and thrown away is only a manual check. That is why lesson 7 made the check script a task and put it in the repository. An item with nothing but a one-off check is "not verified", and the verdict is no-go.
- **Changed code must have one document that owns it.** This is set by the must card (a rule this project always keeps) `rec.kb.covers-owner`. Only when a spec owns a path through `covers` can the gate say "this spec needs updating" when that path changes later. Without an owning spec, changed code drifts away from its documents without anyone noticing.
- **Planning, spec and code are now linked.** The PRD's `implementation.spec` points at the spec, and the spec's `covers` points at the files. So from a changed file you can follow the chain back to the plan.
- If the question is not about one task but "is strata actually running properly in this project?", use `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .`. It is a read-only check that sorts findings into what blocks, what needs a reason, and what is for reference.

## If you get stuck

| What you see | What to do |
|---|---|
| `stale: <file>` | That file changed after recording. Rerun the check with `record` |
| `failed` or no evidence (exit 2) | Work cannot go on while an item fails. Fix it and rerun with `record` |
| `covers.paths 파일 단위 금지: '…'` (file-level paths not allowed) | Put folders, not files, in `covers.paths` (`tests/`). To own just one file, give the folder that contains it or use `symbols` |
| `W …: type 'planning' 에 '…' 필드 필수` (field required) or `E …: status '…' 는 허용 집합 밖` (outside the allowed set) from the index build | A planning document's front matter is missing a required field or has a wrong status value. A planning document's status is one of `requested`, `planned`, `in-progress`, `on-hold`, `realized` and `archived` |
| "명세 없는 변경 코드 N" (changed code without a spec) does not reach 0 | Write a spec that owns those paths (`strata.kb-update`), or widen an existing spec's `covers` |

## Next lesson

[9. Handoff](09-handoff.md) — with verification done, leave today's work and what remains as a record the next session can read, and close the session.
