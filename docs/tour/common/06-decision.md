---
title: "6. Record a decision"
sidebar: { order: 6 }
status: ready   # draft | ready — only ready pages are published
translated_from: 9949f52d01f4
---

# 6. Record a decision

## What you will do in this lesson

The spec you wrote in lesson 5 still had one unanswered question: "is the new refund window 14 days or 30 days?" In this lesson you answer it in the conversation and watch the agent keep the answer as one **[decision record](../../glossary.md)** file through the `strata.decision` skill. By the end you will know three things.

- What file a choice made in conversation becomes, and where it lives
- That a decision is changed by **superseding** it with a new record, never by editing the old one
- That when a decision creates a rule to keep from now on, the rule is pulled out as a **constraint** (a one-line project rule every session reads) and put into the guidance

## Try it

```text
> Let's go with 14 days. Most of the questions came in between day 8 and day 14, and at 30 days it gets hard to check whether the item was downloaded.
```

The agent takes "let's go with" as a choice meant to last and goes to `strata.decision`. It puts together the decision in one sentence, the reason, and the alternatives that were considered but not chosen, then runs the decision command. The command's fields become the record's fields: `--affects` is the files this decision touches, `--nodes` is the topic (here `refund`), and `--session` is the session that made the decision.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-14-days \
    --topic "환불 신청 기한" \
    --decision "환불 신청 기한은 결제일부터 14일로 한다" \
    --reason "기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다" \
    --affects docs/refund.md --affects planning/refund-2026-12/prd.md --nodes refund \
    --alternative "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다" \
    --alternative "7일 유지: 문의가 계속된다" \
    --session session-2026-12-07-refund-policy
```

It then closes the open question in the spec and changes the second acceptance criterion (AC2) to "the answer to the deadline question is 14 days".

## What you should see

The command writes one record file and rebuilds the index and the vault's reading note from it. The four lines are the locations of those files ("기록" record, "인덱스 재생성" index rebuilt, "DEC 노트" decision note).

```text
DEC-2026-12-07-01 기록: ~/workspace/shop-docs/.strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
인덱스 재생성: ~/workspace/shop-docs/.strata/decisions.yaml
DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
```

Open the record file and you see one decision in one file. Check here that the reason and the alternatives you gave the command all made it in.

```yaml
# Decision Record — 정본 (1 결정 = 1 파일)
decision:
  id: "DEC-2026-12-07-01"
  date: "2026-12-07"
  session: "session-2026-12-07-refund-policy"
  topic: "환불 신청 기한"
  decision: |
    환불 신청 기한은 결제일부터 14일로 한다
  reason: |
    기한 문의의 대부분이 8~14일 사이에 들어왔고, 30일은 디지털 상품의 다운로드 여부를 확인하기 어려워진다
  alternatives:
    - "30일: 문의는 거의 다 덮지만 다운로드 여부 확인 기간이 길어진다"
    - "7일 유지: 문의가 계속된다"
  verification_tier: "solo"
  affects:
    - "docs/refund.md"
    - "planning/refund-2026-12/prd.md"
  nodes:
    - "refund"
```

The record lives in the code repository, so it must be committed before other machines can read it. Closing a session commits only the vault automatically, so this check tells you when a record is still uncommitted (the warning says two files are uncommitted and that other machines cannot read the original until the repository is committed).

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision check-uncommitted --project-dir .
경고: shop-docs — repo .strata/decisions* 에 미커밋 레코드/인덱스 2건. 세션 종료 채널은 vault만 커밋하므로 프로젝트 repo 커밋 전까지 다른 머신에서 정본을 읽을 수 없다 (DEC 노트 미러는 vault로 전달되지만 정본은 아님):
  ?? .strata/decisions.yaml
  ?? .strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
(경고 2건 — 차단 아님. 커밋: git add ~/workspace/shop-docs/.strata/decisions ~/workspace/shop-docs/.strata/decisions.yaml)
```

The last line gives the paths to commit. It is only a warning and does not block the work (exit code 0).

The agent shows the files it will commit and how to undo it, asks, and then commits.

Check: you are done when the agent's reply has a decision id, there is a record file in `.strata/decisions/`, and a note with the same id appeared in the vault's `decisions/`.

## What happened

- **The record in the repository is the original; the note in the vault is a copy.** When they disagree, `.strata/decisions/DEC-…yaml` is the source of truth. `.strata/decisions.yaml` (the index) and the vault's `decisions/DEC-2026-12-07-01.md` (the reading note) are [generated views](../../glossary.md) the command rebuilt from that original, so you do not edit them by hand — any edit is overwritten the next time they are generated.
- **Why the alternatives and the reason are kept.** Months later, when someone asks "why not 30 days?", the conversation will be gone. What was not chosen, and why it lost, has to be in the record for anyone to argue it again.
- **Decisions are only superseded.** If the window changes again, you do not edit the record; you write a new one that points at the old one with `--supersedes`. Below is a real run on a copy of the same project (the next lessons of the tour keep 14 days). Look at the first line of `decision list` — the old decision now shows what superseded it. The `⚠` line warns that no alternatives were given.

  If you follow along, watch out for one thing. The copy's project name is also `shop-docs`, so the new decision's note appears right in your vault's `projects/shop-docs/decisions/`. When you are done, go back to the original repository and run `decision regen-index` to rebuild the vault's notes from the original records (the notes made from the copy are removed).

  ```sh
  $ cp -R ~/workspace/shop-docs /tmp/shop-docs-copy && cd /tmp/shop-docs-copy
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-30-days --topic "환불 신청 기한" \
      --decision "환불 신청 기한은 결제일부터 30일로 한다" --reason "14일 뒤에도 기한 문의가 줄지 않았다" \
      --affects docs/refund.md --nodes refund --supersedes DEC-2026-12-07-01 \
      --date 2027-01-15   # a date is given to mimic a month later; normally leave it out and it is today
  ⚠ 검토한 대안이 없음 — 있었다면 --alternative '대안: 진 이유' 로 남기세요 (<DEC-id>)
  DEC-2027-01-15-01 기록: …
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision list --project-dir .
  DEC-2026-12-07-01  환불 신청 기한  [superseded → DEC-2027-01-15-01]
  DEC-2027-01-15-01  환불 신청 기한
  $ cd ~/workspace/shop-docs   # back in the original repository, restore the vault's notes
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision regen-index
  인덱스 재생성 완료: 1건 → ~/workspace/shop-docs/.strata/decisions.yaml
  DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
  DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
  ```

  The old record file does not change by a single character. The "superseded" mark is added by the index and the note, reading backwards from the new record. History is never lost, and quoting a superseded rule as if it were current shows up in the index. To retire a decision without a new one, use `decision withdraw`.
- **When a decision creates a rule, pull it out as a constraint.** "The window is 14 days" is also a rule the guide must keep from now on. If it lives only inside the decision record, the next worker will not see it. So in the same session the agent adds one line to the project's constraint list (`.strata/constraint-registry.yaml`), with the decision id as its source and a check command as the way to verify it (that check is built in lesson 7).

  ```yaml
  constraints:
    - id: "CON-shop-docs-001"
      source_adr: "DEC-2026-12-07-01"
      severity: "blocking"
      scope: "docs"
      rule: "안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다"
      verification: "python3 tests/check_refund_doc.py 가 exit 0"
      status: "active"
  ```

  Regenerate the guidance (`wizard.py generate . --apply`, the wizard from lesson 3) and the constraint appears in `AGENTS.md` under "프로젝트 제약" (project constraints). From now on every session opened in this project reads the rule at the start.

  ```text
  ## 프로젝트 제약

  `.strata/constraint-registry.yaml` 요약 (1건 active). 범위·근거는 파일에서 읽는다.
  - **CON-shop-docs-001** (blocking) 안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다
  ```

## If you get stuck

| What you see | What to do |
|---|---|
| `⚠ 검토한 대안이 없음` (no alternatives considered) | It is a warning. If you did consider alternatives, record them with `--alternative '대안: 진 이유'` (alternative: why it lost) |
| `미커밋 레코드/인덱스 N건` (N uncommitted records/indexes) | Commit the record and the index to the code repository. Vault sync does not commit the code repository |
| The agent leaves the decision in the conversation and moves on | Say "record what we just decided". Sessions end without warning, so a decision is recorded on the spot |
| You are not sure it is a decision | If the choice is hard to undo later or ties other work to it, it is a decision. Local implementation choices such as a function name are not recorded |

## Next lesson

[7. Tasks and building](07-task-and-build.md) — turn the spec, now with its decision, into actual work and finish it piece by piece with evidence. You will also see how the constraint you just made travels into that work.
