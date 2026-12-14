---
title: "9. 交接"
sidebar: { order: 9 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: a5244e4aacdb
---

# 9. 交接

## 本课要做的事

第 8 课里，今天做的事已连同证据一起得到确认。现在关闭会话。说一声“handoff”，`strata.handoff` 技能就会把
**[交接](../../glossary.md)**写入 vault。交接是为了让下一个会话**不依赖这段对话**也能接着做而留下的记录，包含四方面内容。

- 完成了什么，证据是什么
- 还剩什么，为什么受阻，什么能解除阻碍
- 做了哪些决策
- 下一个人需要注意什么

最后让 `sessions/latest.md` 指向这份记录，下一个会话就能马上找到从哪里开始读。学完本课，你可以自己确认会话是否已正确关闭。

## 动手试试

```text
> handoff
```

智能体先生成交接的骨架。这条命令在创建带空白小节的文件时，会一并重新运行第 6 课决策记录是否已提交的检查和第 8 课的覆盖率门禁，
并把门禁找到的主题节点预先填进文件的头部信息。

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" handoff refund-policy "환불 정책 개정 — 기획·명세·결정·안내 문서"
```

智能体填好各小节，把第 7 课订单文件（order）的 `status` 改为 `done`，再写上下一个会话要做的事（`--next`）及其理由，然后关闭会话。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" ledger close "$STRATA_VAULT/projects/shop-docs/sessions/session-2026-12-07-refund-policy.md" \
    --next "기획 묶음 refund-2026-12 를 strata.review 로 새 컨텍스트에서 검사하고, 사유 칸 건을 alice 에게 묻는다" \
    --reason "진행 중 두 항목이 남음"
```

## 看到这些就对了

### 骨架

这是骨架命令的输出。从上到下依次是：决策记录提交确认、覆盖率门禁、交接文件生成（`핸드오프 생성`）、链接检查、vault 提交。
最后出现 `✅ 핸드오프 준비 완료`（交接准备完成）就可以了。链接检查中的 `새 위반 0건`（新违规 0 处）表示本次会话没有新弄坏任何链接。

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

### 填好的交接（节选）

这是智能体填好的交接。尤其要看 `## 진행 중`（进行中）这一节：每项剩余工作都成对写着受阻的原因（`blocker`）和解除阻碍的条件
（`unblocked_by`）。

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
  # … 规划包、所属规格的条目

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

实际文件中，每一节的内容都放在 ```` ```yaml ```` 块里。不要手动修改小节标题。

### 关闭

这是 `ledger close` 的输出。关闭前会再运行一次门禁（`통과 — 경고 없음`，通过——无警告），最后一行会再次显示下一个会话要做的事。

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

关闭后查看 `sessions` 文件夹，`latest.md` 指向今天的交接。下一个会话就是通过这个链接找到今天的记录的。

```sh
$ ls "$STRATA_VAULT/projects/shop-docs/sessions"
latest.md
session-2026-12-07-refund-policy.md
$ readlink "$STRATA_VAULT/projects/shop-docs/sessions/latest.md"
session-2026-12-07-refund-policy.md
```

确认：门禁显示 `통과 — 경고 없음`，每个进行中事项都有 `blocker` 和 `unblocked_by`，`latest.md` 指向今天的交接，就算完成。

## 发生了什么

- **交接是为下一个会话准备的。** 下一个会话的智能体不知道今天的对话。它读的只有这个文件和其中的链接（订单文件、规格、决策）。
  所以“完成”里写改动的文件和证据，“决策事项”里只写决策 id——决策的内容以第 6 课的记录文件为准，不在这里重复。
- **剩余工作要同时写明受阻原因和解除条件。** 这是 must 卡片 `rec.handoff.pending-has-blocker` 规定的。
  只写一句“等待用户”，谁也不知道在等什么，这样的事项只会一个会话接一个会话地往后推。如果某个事项只能在特定机器上解除，
  就在 `machine:` 里写上那台机器的别名。
- **“判断过程”是回顾的素材。** 用几行记下问过人的问题和答案、推翻过的判断及其原因。日后回顾“怎么会变成这样？”时，
  那些还不够格写成决策记录的判断就在这里。
- **关闭时重新运行门禁。** 骨架阶段出现的 `nodes 누락`（缺少 nodes）警告，因为交接头部信息里加入了 `nodes: ["refund"]`，
  到关闭时变成了“通过”。如果门禁给出会阻止工作的等级，就不要把会话标记为完成后关闭，而是先写规格，或留下理由和期限后再关闭。
- **只提交本会话写下的内容。** 两条命令都只提交 vault 的 `projects/shop-docs/`（自动生成的节点页面除外）。
  不会把其他会话写的文件一起提交，也不会触碰代码仓库。
- 如果本会话把进度写进了智能体的记忆，智能体会建议把它移到交接里（`kb hygiene --memory`）。本次会话没有使用记忆。

## 遇到问题时

| 看到的内容 | 怎么做 |
|---|---|
| `오류: 이미 존재 — …`（错误：已存在） | 同一天已有同名的交接。换一个名字（slug） |
| `vault-git 경고: push 실패 (오프라인?)`（推送失败） | vault 没有远程仓库时总会出现。提交已在本地完成 |
| 关闭以 exit 4 结束 | 出现了基线之外的新链接违规。用 `kb link-check --project shop-docs` 查看并修好链接后再关闭（重复关闭没有问题） |
| 想在 `next_session: null` 的状态下关闭 | 写上下一步要做的事；如果确实没有，就用 `--next none --reason "<理由>"` 关闭 |
| `미커밋 레코드/인덱스`（未提交的记录/索引）警告 | 像第 6 课那样，提交代码仓库里的决策记录 |

## 下一课

[10. 在下一次会话中继续](10-resume.md)——第二天打开新会话，看一个完全不记得今天工作的智能体如何仅凭这份交接回到停下的地方。
