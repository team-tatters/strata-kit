---
title: 용어
status: ready   # draft | ready — ready 만 공개된다
---

# 용어

## 요약

문서를 읽다가 낯선 낱말을 만났을 때 찾아보는 페이지입니다. 한글 용어를 가나다순으로, 그 뒤에 영문 용어를 알파벳순으로 한 줄씩 정의합니다. 한 줄로 부족하면 오른쪽 문서에서 자세히 읽을 수 있습니다.

## 표

| 용어 | 뜻 | 자세히 |
|---|---|---|
| 검사 묶음 | 등급을 함께 받는 규칙의 묶음. `layers`, `naming`, `rules`, `coverage`, `links`, `stages`, `boundaries` 가 있습니다 | [검사와 등급](concepts/grades-and-checks.md) |
| 결정 기록 | 아키텍처 결정 한 건을 담은 파일. 결정 기록 명령으로만 쓰고, 바꿀 때는 새 결정으로 대체하거나 철회합니다 | [결정 기록하기](guides/record-a-decision.md) |
| 결정 노트 | 결정 기록에서 생성되어 vault 의 `decisions/` 에 놓이는 사람용 사본. 손으로 고치지 않습니다 | [기록이 놓이는 곳](concepts/where-records-live.md) |
| 구현 검토 | 기획 문서 끝의 절과 `implementation` 블록. 기획이 코드에 어떻게 구현되었는지를 항목마다 적습니다 | [명세와 수렴](concepts/specs-and-convergence.md) |
| 구현을 기록한 명세 | 지금 코드가 실제로 하는 일을 적은 지식 문서(as-built). 코드가 바뀔 때마다 그 자리에서 고칩니다 | [명세와 수렴](concepts/specs-and-convergence.md) |
| 기본 규칙 | 모든 프로젝트가 따르는 must 카드 여덟 장(constitution). 마법사가 끄지 않습니다 | [카드와 기본 규칙](concepts/cards-and-constitution.md) |
| 기준선 | 도입할 때 이미 있던 문제의 목록. 기준선 안의 문제는 등급을 받지 않고, 새 문제만 셉니다 | [검사와 등급](concepts/grades-and-checks.md) |
| 기획 묶음 | 바깥의 기획 원천을 원문, 근거(사실 목록·대조표), 정리본으로 나눠 담은 폴더 | [기능 명세 쓰기](guides/write-a-spec.md) |
| 노드 | 사람이 읽는 목차의 주제 단위. 명세, 결정, 세션 기록을 한 화면에 모으는 열쇠입니다 | [문서 형식](reference/document-format.md) |
| 덮어쓰기 | default 등급의 실패를 사유와 기한을 적고 잠시 통과시키는 기록. 기한이 지나면 효력을 잃습니다 | [검사와 등급](concepts/grades-and-checks.md) |
| 등급 | 검사 결과가 일을 멈추게 하는 강도. advisory(알리기만), default(덮어쓰기가 없으면 막음), block(항상 막음) | [검사와 등급](concepts/grades-and-checks.md) |
| 레이어 | 코드가 맡는 역할에 따라 나눈 층. 레이어 사이에는 참조할 수 있는 방향이 정해져 있고, 검사기가 그 방향을 지키게 합니다 | [레이어와 이름](concepts/layers-and-naming.md) |
| 레이어 지도 | 프로젝트의 경로마다 레이어를 적은 파일(`.strata/layer-map.yaml`). 훅과 검사기는 마커가 아니라 이 지도와 경로로 레이어를 판단합니다 | [레이어와 이름](concepts/layers-and-naming.md) |
| 마법사 | 프로젝트를 진단하고 카드를 제안해, 승인을 받은 뒤 지침 파일을 만드는 도구(`tools/wizard.py`) | [첫 프로젝트에 지침 만들기](getting-started/02-first-project.md) |
| 마커 | 파일의 레이어나 도메인을 적는 주석(`@strata:layer L2`). 지금은 사람이 읽고 검색하는 용도입니다 | [레이어와 이름](concepts/layers-and-naming.md) |
| 머리말 | 세션 시작 때 보이는 몇 줄. 프로젝트, must 카드, 다음 할 일, 마지막 핸드오프를 보여 줍니다 | [첫 세션](getting-started/03-first-session.md) |
| 바라는 명세 | 만들고 싶은 것의 목표, 범위, 증거가 붙은 인수 기준, 제약, 차이 목록 | [명세와 수렴](concepts/specs-and-convergence.md) |
| 배치 | Tier P 를 코드 저장소 안(embedded)에 둘지 vault 안(detached)에 둘지의 선택 | [기록이 놓이는 곳](concepts/where-records-live.md) |
| 배치 매니페스트 | 프로젝트 id, 배치, 검사 묶음의 등급을 적는 Tier P 파일 `profile.yaml` | [기록이 놓이는 곳](concepts/where-records-live.md) |
| 생성 뷰 | 인덱스, 결정 노트, 노드 페이지, 검색 색인처럼 원본에서 만들어지는 문서. 손으로 고치지 않습니다 | [기록이 놓이는 곳](concepts/where-records-live.md) |
| 선점 | 오더를 시작하기 전에 "지금 이 기계의 이 세션이 하고 있다" 고 오더 파일에 적어 두는 것. 다른 세션이 같은 일을 겹쳐 하지 않게 합니다 | [투어: 태스크와 구현](tour/common/07-task-and-build.md) |
| 수렴 | 바라는 명세와 구현을 기록한 명세가 같아지는 것. strata-kit 에서 "완료" 의 뜻입니다 | [명세와 수렴](concepts/specs-and-convergence.md) |
| 스킬 | 에이전트가 따르는 절차. 단계마다 남길 증거가 있고 검증 항목이 참이어야 끝납니다 | [스킬과 작업 흐름](concepts/skills-and-flow.md) |
| 압력 시나리오 | 스킬마다 둔 시험. 스킬 없이 돌리면 에이전트가 단계를 건너뛰고, 스킬이 있으면 절차를 따르는지 확인합니다 | [스킬과 작업 흐름](concepts/skills-and-flow.md) |
| 어긋남 판정 | 기획과 코드가 다를 때 사람이 고르는 네 가지 판정: 정합, 문서가 낡음, 기획 누락, 구현 결함 | [기획과 구현의 어긋남 판정](guides/judge-a-divergence.md) |
| 어댑터 | 코어에서 생성되어 특정 앱이 읽는 파일. Claude Code 플러그인, Codex 번들, `AGENTS.md`·`CLAUDE.md` | [전체 그림](concepts/overview.md) |
| 역할 | 일을 나누어 맡는 단위. builder, worker, reviewer, supporter, operator, librarian 여섯이 있습니다 | [스킬과 작업 흐름](concepts/skills-and-flow.md) |
| 오더 | 승인된 명세를 레이어·작업자마다 태스크 파일로 나눈 작업 지시 | [스킬과 작업 흐름](concepts/skills-and-flow.md) |
| 인수 기준 | 일이 끝났을 때 참이어야 할 조건. 바라는 명세에 항목마다 증거와 함께 적습니다 | [기능 명세 쓰기](guides/write-a-spec.md) |
| 재대조 | 구현됨으로 적힌 기획인데 그 코드가 바뀌어, 기획과 코드를 다시 맞춰 봐야 하는 상태 | [기획과 구현의 어긋남 판정](guides/judge-a-divergence.md) |
| 조건부 카드 | vault 를 쓰는지 같은 프로젝트의 사실이 맞으면 묻지 않고 must 로 켜지는 카드 | [카드와 기본 규칙](concepts/cards-and-constitution.md) |
| 지식 기반 엔진 | vault 를 읽고 쓰는 명령줄 도구 `kb` 와 같은 기능의 MCP 서버. 검색, 게이트, 결정 기록 명령을 담습니다 | [전체 그림](concepts/overview.md) |
| 진입 스킬 | 모든 세션이 시작하는 스킬 `using-strata`. 머리말을 보이고 일을 맡는 스킬로 보냅니다 | [스킬과 작업 흐름](concepts/skills-and-flow.md) |
| 채택형 카드 | 마법사가 채택할지 묻고, 채택하면 그 프로젝트에서 must 가 되는 카드 | [카드와 기본 규칙](concepts/cards-and-constitution.md) |
| 추천 카드 | 규칙 한 개를 주장, 강도, 적용 조건, 근거, 반례, 검증으로 적은 파일 | [카드와 기본 규칙](concepts/cards-and-constitution.md) |
| 커버리지 게이트 | 세션을 닫을 때 바뀐 코드를 소유 명세와 이어 보고, 소유 명세도 `doc_change` 선언도 없는 변경을 세는 검사 | [명세와 수렴](concepts/specs-and-convergence.md) |
| 컨텍스트 압축 (컴팩션) | 앱이 긴 대화를 줄이는 것. 그 직전에 훅이 진행 상태를 파일로 남깁니다 | [핸드오프와 이어 가기](guides/handoff-and-resume.md) |
| 코어 | 도구와 무관한 방법론 자체. 기본 규칙, 추천 카드, 역할, 레이어·이름 규칙, 스킬, 문서가 들어 있고 어댑터는 여기서 만들어집니다 | [전체 그림](concepts/overview.md) |
| 프로필 | 스택마다 묶은 카드 선택, 레이어 지도, 검사기 틀, 컨벤션. active 와 draft 가 있습니다 | [프로필 목록](reference/profiles.md) |
| 하네스 | Claude Code·Codex 처럼 에이전트를 돌리는 앱 | [다른 앱에서 쓰기](guides/other-harnesses.md) |
| 핸드오프 | 세션을 닫을 때 vault 에 남기는 기록. 끝낸 일, 진행 중인 일과 막힌 이유, 결정, 주의 사항이 들어갑니다 | [핸드오프와 이어 가기](guides/handoff-and-resume.md) |
| 활성 파일 | 진행 중인 세션의 상태를 적는 기계별 파일(`.strata/local/active/`). 머리말의 다음 할 일이 여기서 나옵니다 | [핸드오프와 이어 가기](guides/handoff-and-resume.md) |
| 훅 | 세션 시작, 컨텍스트 압축 직전, 파일 편집 같은 정해진 순간에 앱이 자동으로 실행하는 명령 | [핸드오프와 이어 가기](guides/handoff-and-resume.md) |
| `covers` | 구현을 기록한 명세가 자신이 정본인 코드 표면(경로, 심볼, 엔드포인트, 테이블)을 적는 칸. 한 표면의 소유자는 하나입니다 | [명세와 수렴](concepts/specs-and-convergence.md) |
| detached | Tier P 를 vault 에 두고 코드 저장소에는 아무것도 커밋하지 않는 배치 | [팀 저장소에서 혼자 쓰기](guides/use-in-a-team-repo-alone.md) |
| `doc_change: none` | 코드는 바꿨지만 형상은 그대로라서 문서를 고치지 않았다는 세션의 선언. 사유가 꼭 있어야 합니다 | [명세와 수렴](concepts/specs-and-convergence.md) |
| embedded | Tier P 를 코드 저장소의 `.strata/` 에 두는 기본 배치 | [기록이 놓이는 곳](concepts/where-records-live.md) |
| frontmatter | 문서 맨 위의 YAML 칸. 문서의 종류와 상태를 적습니다. 세션을 열 때 보이는 머리말과는 다른 것입니다 | [문서 형식](reference/document-format.md) |
| ledger | 여러 세션이 차례로 덧붙이는 진행 기록 파일. 닫을 때 다음 세션을 지정합니다 | [핸드오프와 이어 가기](guides/handoff-and-resume.md) |
| MCP | 앱이 바깥 도구를 부르는 표준 방식. 지식 기반 엔진도 MCP 서버로 같은 기능을 냅니다 | [다른 앱에서 쓰기](guides/other-harnesses.md) |
| must · should · may | 카드의 강도. must 는 협상하지 않고, should 는 사유와 함께 끌 수 있고, may 는 조언입니다 | [카드와 기본 규칙](concepts/cards-and-constitution.md) |
| no-go | 커버리지 게이트의 등급이 해결되지 않아 세션을 완료로 닫을 수 없는 상태 | [명세와 수렴](concepts/specs-and-convergence.md) |
| Tier L · P · V | 파일이 놓이는 세 자리. L 은 기계마다 다른 휘발성 상태, P 는 프로젝트의 지침, V 는 vault 의 이력과 산출물 | [기록이 놓이는 곳](concepts/where-records-live.md) |
| vault | 세션 기록, 태스크, 지식 문서, 측정이 쌓이는 평범한 Markdown 폴더. 엔진은 `STRATA_VAULT` 로 찾습니다 | [기록이 놓이는 곳](concepts/where-records-live.md) |
