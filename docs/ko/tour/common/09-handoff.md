---
title: "9. 핸드오프"
sidebar: { order: 9 }
status: ready   # draft | ready — ready 만 공개된다
---

# 9. 핸드오프

## 이 레슨에서 할 일

8 레슨에서 오늘 한 일이 증거와 함께 확인되었습니다. 이제 세션을 닫습니다. "handoff" 라고 말하면 `strata.handoff` 스킬이
**[핸드오프](../../glossary.md)** 를 vault 에 씁니다. 핸드오프는 다음 세션이 **이 대화 없이** 이어 갈 수 있게 남기는
기록이고, 네 가지를 담습니다.

- 무엇을 끝냈고, 그 증거는 무엇인가
- 무엇이 남았고, 왜 막혔고, 무엇이 풀어 주는가
- 어떤 결정을 했나
- 다음 사람이 무엇을 주의해야 하나

마지막으로 `sessions/latest.md` 가 이 기록을 가리키게 해서, 다음 세션이 어디서부터 읽을지 바로 찾게 합니다. 레슨을 마치면
세션을 제대로 닫았는지 스스로 확인할 수 있습니다.

## 해 보기

```text
> handoff
```

에이전트는 먼저 핸드오프의 뼈대를 만듭니다. 이 명령은 빈 절이 있는 파일을 만들면서, 6 레슨의 결정 기록이 커밋됐는지와
8 레슨의 커버리지 게이트를 함께 다시 돌리고, 게이트가 찾은 주제 노드를 파일 머리말에 미리 채웁니다.

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" handoff refund-policy "환불 정책 개정 — 기획·명세·결정·안내 문서"
```

에이전트가 절을 채우고, 7 레슨 오더의 `status` 를 `done` 으로 바꾼 뒤, 다음 세션이 할 일(`--next`)과 그 이유를 적어 세션을
닫습니다.

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" ledger close "$STRATA_VAULT/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md" \
    --next "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다" \
    --reason "진행 중 두 항목이 남음"
```

## 이렇게 보이면 된 것

### 뼈대

뼈대 명령의 출력입니다. 위에서부터 결정 기록 커밋 확인, 커버리지 게이트, 핸드오프 파일 생성, 링크 검사, vault 커밋 순서로
찍힙니다. 마지막 `✅ 핸드오프 준비 완료` 가 나오면 됩니다. 링크 검사의 `새 위반 0건` 은 이번 세션이 새로 깨뜨린 링크가 없다는
뜻입니다.

```text
clean — ~/workspace/shop-docs/.strata/decisions 미커밋 레코드 없음
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
📝 핸드오프 생성: ~/workspace/vault/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md
핸드오프는 vault(Tier V)에 작성됩니다 — 프로젝트 repo 커밋 불필요.
Builder가 내용을 채운 뒤 vault 동기화가 실행됩니다.
링크 검사: 전체 위반 1건 (broken 1) · 참고(생성 문서·원문 불변 문서·대체 문서 참조) 1건 · 기준선 0건 · 새 위반 0건 · 고쳐짐 0건
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 13 files changed, 395 insertions(+), 2 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
✅ 핸드오프 준비 완료
```

### 채운 핸드오프 (줄임)

에이전트가 채운 핸드오프입니다. 특히 `## 진행 중` 절을 보세요. 남은 일마다 막힌 이유(`blocker`)와 그것을 풀어 줄 조건
(`unblocked_by`)이 짝으로 적혀 있습니다.

```markdown
---
title: "session 2026-12-07 refund-policy"
type: session
project: shop-docs
machine: <machine>
created: 2026-12-07
topic: "환불 정책 개정 — 기획·명세·결정·안내 문서"
nodes: ["refund"]
orders: ["[[projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order]]"]
kb_updates: ["[[refund-guide]]", "constraint-registry CON-shop-docs-001"]
next_session: "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다"
---

> 커버리지: 명세 없는 변경 코드 0 · 후보 0

## 완료
completed:
  - description: "오더 2026.12.07-01 task-01·02 — 안내 문서 검사와 자주 묻는 질문 형식의 안내 문서"
    files_created: ["tests/check_refund_doc.py"]
    files_modified: ["docs/refund.md"]
    tests_passed: true
    evidence: ".strata/local/verify/session-2026-12-07-refund-policy.yaml — passed · fresh"
  # … 기획 묶음, 소유 명세 항목

## 진행 중
in_progress:
  - description: "기획 묶음 refund-2026-12 를 새 컨텍스트에서 검사 (strata.review)"
    blocker: "묶음을 쓴 이 세션은 자기 글을 검사할 수 없다"
    unblocked_by: "새 세션이 묶음을 읽고 kb planning check 와 리뷰를 돌림"
  - description: "환불 요청에 사유 칸을 더하자는 의견 (대조표 9행, 코드 행선지)"
    blocker: "안내 문서 저장소 밖(주문 서비스)의 일이라 이 프로젝트에서 할 수 없다"
    unblocked_by: "alice 가 주문 서비스 쪽 기획으로 넘길지 정함"

## 결정 사항
decisions_made:
  - "DEC-2026-12-07-01"

## 판단 과정
judgement:
  - asked: "새 환불 기한은 14일인가 30일인가"
    answered: "alice — 14일. 문의 대부분이 8~14일에 몰렸고 30일은 다운로드 확인이 어려움"
  - reversed: "안내 문서에 '어디서 신청하나요' 질문을 넣었다가 뺌"
    why: "PRD 에 없는 내용이라 명세 밖의 추가였다"

## 주의 사항
warnings:
  - "기한을 바꾸려면 DEC-2026-12-07-01 을 먼저 대체한다 (CON-shop-docs-001). 문서와 검사를 같이 고친다"
```

실제 파일에서는 각 절의 내용이 ```` ```yaml ```` 블록 안에 들어 있습니다. 절 제목은 손으로 바꾸지 않습니다.

### 닫기

`ledger close` 의 출력입니다. 닫기 직전에 게이트를 한 번 더 돌리고, 마지막 줄에 다음 세션이 할 일을 되풀이해 보여 줍니다.

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  통과 — 경고 없음
vault commit: session shop-docs 2026-12-07: 환불 정책 개정 — 기획·명세·결정·안내 문서 ( 2 files changed, 40 insertions(+), 32 deletions(-))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
closed → next=기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다
```

닫은 뒤 `sessions` 폴더를 보면 `latest.md` 가 오늘의 핸드오프를 가리키고 있습니다. 다음 세션은 이 링크로 오늘의 기록을
찾습니다.

```sh
$ ls "$STRATA_VAULT/projects/shop-docs/sessions"
latest.md
session-2026-12-07-refund-policy.md
$ readlink "$STRATA_VAULT/projects/shop-docs/sessions/latest.md"
session-2026-12-07-refund-policy.md
```

확인: 게이트가 "통과 — 경고 없음" 이고, 진행 중 항목마다 `blocker` 와 `unblocked_by` 가 있고, `latest.md` 가 오늘의
핸드오프를 가리키면 된 것입니다.

## 무슨 일이 일어났나

- **핸드오프는 다음 세션을 위한 것입니다.** 다음 세션의 에이전트는 오늘 대화를 모릅니다. 읽는 것은 이 파일과 거기 걸린
  링크(오더, 명세, 결정)뿐입니다. 그래서 "완료" 에는 바꾼 파일과 증거를 적고, "결정 사항" 에는 결정 id 만 적습니다 — 결정의
  내용은 6 레슨의 기록 파일이 기준이므로 여기에 다시 옮기지 않습니다.
- **남은 일에는 막힌 이유와 풀리는 조건이 함께 있습니다.** 이것은 must 카드 `rec.handoff.pending-has-blocker` 가 정한
  것입니다. "사용자 대기" 한 줄로는 무엇을 기다리는지 아무도 모르고, 그런 항목은 세션마다 넘어가기만 합니다. 특정 기계에서만
  풀리는 항목이면 `machine:` 에 그 기계의 별칭을 적습니다.
- **"판단 과정" 은 회고의 재료입니다.** 사람에게 물은 것과 그 답, 뒤집은 판단과 그 이유를 몇 줄 남깁니다. 나중에 "왜 이렇게
  됐지?" 를 돌아볼 때, 결정 기록으로 남길 만큼 크지 않은 판단들이 여기 있습니다.
- **닫을 때 게이트를 다시 돌립니다.** 뼈대 때 나온 "nodes 누락" 경고는 핸드오프 머리말에 `nodes: ["refund"]` 가 들어가면서
  닫을 때 "통과" 로 바뀌었습니다. 게이트가 일을 막는 등급을 내면 세션을 완료로 닫지 않고, 명세를 쓰거나 사유와 기한을 남긴 뒤
  닫습니다.
- **커밋은 이 세션이 쓴 것만.** 두 명령 모두 vault 의 `projects/shop-docs/` 만 커밋합니다(자동 생성되는 노드 페이지는 제외).
  다른 세션이 쓴 파일을 함께 올리지 않고, 코드 저장소는 건드리지 않습니다.
- 이 세션이 진행 상태를 에이전트의 메모리에 적었다면, 에이전트는 그것을 핸드오프로 옮기자고 제안합니다(`kb hygiene --memory`).
  이번 세션은 메모리를 쓰지 않았습니다.

## 막히면

| 보이는 것 | 할 일 |
|---|---|
| `오류: 이미 존재 — …` | 같은 날 같은 이름의 핸드오프가 있습니다. 다른 이름(slug)을 씁니다 |
| `vault-git 경고: push 실패 (오프라인?)` | vault 에 원격이 없으면 늘 나옵니다. 커밋은 로컬에 됐습니다 |
| 닫기가 exit 4 로 끝난다 | 기준선 밖의 새 링크 위반입니다. `kb link-check --project shop-docs` 로 보고 링크를 고친 뒤 다시 닫습니다(다시 닫아도 됩니다) |
| `next_session: null` 인 채로 닫으려 한다 | 다음 할 일을 적거나, 정말 없으면 `--next none --reason "<이유>"` 로 닫습니다 |
| `미커밋 레코드/인덱스` 경고 | 6 레슨처럼 코드 저장소의 결정 기록을 커밋합니다 |

## 다음 레슨

[10. 다음 세션에서 이어 가기](10-resume.md) — 다음 날 새 세션을 열어, 오늘 일을 기억하지 못하는 에이전트가 이 핸드오프만으로
멈춘 자리에 돌아오는 것을 봅니다.
