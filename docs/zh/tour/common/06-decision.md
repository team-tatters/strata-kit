---
title: "6. 记录决策"
sidebar: { order: 6 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 9949f52d01f4
---

# 6. 记录决策

## 本课要做的事

第 5 课写的规格里还留着一个没有答案的问题——“新退款期限是 14 天还是 30 天”。本课在对话中回答这个问题，看智能体用 `strata.decision` 技能把答案留在一个**[决策记录](../../glossary.md)**文件里。学完本课，你会知道三件事：

- 对话中定下的事会以什么样的文件留下、放在哪里
- 修改决策时不改旧记录，而是用新记录**替代**
- 决策如果产生了今后必须遵守的规则，就把这条规则提取为**约束**（所有会话都会读的一行项目规则）写进指引

## 动手试试

```text
> 就定 14 天吧。大部分询问是在第 8~14 天之间来的，30 天的话就很难确认是否已经下载。
```

智能体把“就定……吧”理解为今后也会保持的选择，转到 `strata.decision`。它整理出一句话的决策、理由、考虑过但没有选择的备选方案，然后运行决策记录命令。命令的各栏就是记录的各栏：`--affects` 是这个决策触及的文件，`--nodes` 是主题（这里是 `refund`），`--session` 是做出这个决策的会话。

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

参数中的字符串是教程运行时的韩语，意思是：主题“退款申请期限”；决策“退款申请期限为自支付日起 14 天”；理由“期限相关询问大多在第 8~14 天之间到来，30 天则难以确认数字商品是否已下载”；备选方案“30 天：几乎能覆盖所有询问，但确认是否下载的期间变长”“维持 7 天：询问会继续”。

然后关闭规格中的未决问题，把第二条验收标准（AC2）改为“期限问题的回答是 14 天”。

## 看到这些就对了

命令写入一个记录文件，并从这个记录重新生成索引和 vault 中供阅读的笔记。四行分别是这四个文件的位置。

```text
DEC-2026-12-07-01 기록: ~/workspace/shop-docs/.strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
인덱스 재생성: ~/workspace/shop-docs/.strata/decisions.yaml
DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
```

`기록` 是记录，`인덱스 재생성` 是索引重新生成，`DEC 노트` 是决策笔记（生成 1 条笔记、生成静态索引）。

打开记录文件，可以看到一个决策就是一个文件。在这里确认你给命令的理由和备选方案是否都写进去了。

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

记录在代码仓库里，所以要提交之后其他机器才能读到。关闭会话时会自动提交的只有 vault，因此如果还有未提交的记录，下面这个检查会提醒你。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision check-uncommitted --project-dir .
경고: shop-docs — repo .strata/decisions* 에 미커밋 레코드/인덱스 2건. 세션 종료 채널은 vault만 커밋하므로 프로젝트 repo 커밋 전까지 다른 머신에서 정본을 읽을 수 없다 (DEC 노트 미러는 vault로 전달되지만 정본은 아님):
  ?? .strata/decisions.yaml
  ?? .strata/decisions/DEC-2026-12-07-01-refund-window-14-days.yaml
(경고 2건 — 차단 아님. 커밋: git add ~/workspace/shop-docs/.strata/decisions ~/workspace/shop-docs/.strata/decisions.yaml)
```

警告的意思是：有 2 个未提交的记录/索引；会话结束时只提交 vault，所以在提交项目仓库之前，其他机器读不到权威版本（决策笔记副本会传到 vault，但它不是权威版本）；最后一行是“2 个警告——不阻止。提交：git add …”。

最后一行是要提交的路径。这只是警告，不会阻止工作（退出码 0）。

智能体展示要提交的文件和回退方法，得到确认后再提交。

确认：智能体的回答里有决策 id，`.strata/decisions/` 中出现了记录文件，vault 的 `decisions/` 中出现了同一 id 的笔记，就对了。

## 发生了什么

- **原件是仓库里的记录文件，vault 里的笔记是副本。** 内容不一致时以 `.strata/decisions/DEC-…yaml` 为准（权威版本）。`.strata/decisions.yaml`（索引）和 vault 的 `decisions/DEC-2026-12-07-01.md`（供阅读的笔记）是命令从原件重新生成的[生成视图](../../glossary.md)，不要手动修改——改了也会在下次生成时被覆盖。
- **为什么要留下备选方案和理由。** 几个月后有人问“为什么不是 30 天？”时，对话早已不在。没被选中的方案和落选的理由必须在记录里，到时候才能重新讨论。
- **决策只能被替代。** 如果期限又要改，不修改记录，而是写一条用 `--supersedes` 指向旧记录的新记录。下面是在同一项目的副本上实际运行的结果（教程的后续课程仍按 14 天进行）。要注意的是 `decision list` 的第一行——旧决策旁边标出了被什么替代。

  如果要跟着做，有一点需要注意。副本的项目名也是 `shop-docs`，所以新决策的笔记会直接生成在你的 vault 的 `projects/shop-docs/decisions/` 中。看完之后，回到原来的仓库，用 `decision regen-index` 按原来的记录重新生成 vault 中的笔记（在副本中生成的笔记会被删除）。

  ```sh
  $ cp -R ~/workspace/shop-docs /tmp/shop-docs-copy && cd /tmp/shop-docs-copy
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision add --slug refund-window-30-days --topic "환불 신청 기한" \
      --decision "환불 신청 기한은 결제일부터 30일로 한다" --reason "14일 뒤에도 기한 문의가 줄지 않았다" \
      --affects docs/refund.md --nodes refund --supersedes DEC-2026-12-07-01 \
      --date 2027-01-15   # 为了模拟一个月后而指定了日期；平时省略即为今天
  ⚠ 검토한 대안이 없음 — 있었다면 --alternative '대안: 진 이유' 로 남기세요 (<DEC-id>)
  DEC-2027-01-15-01 기록: …
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision list --project-dir .
  DEC-2026-12-07-01  환불 신청 기한  [superseded → DEC-2027-01-15-01]
  DEC-2027-01-15-01  환불 신청 기한
  $ cd ~/workspace/shop-docs   # 回到原来的仓库，恢复 vault 中的笔记
  $ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" decision regen-index
  인덱스 재생성 완료: 1건 → ~/workspace/shop-docs/.strata/decisions.yaml
  DEC 노트: DEC 노트 1건 생성 → ~/workspace/vault/projects/shop-docs/decisions
  DEC 노트: 정적 인덱스 생성 → ~/workspace/vault/projects/shop-docs/decisions/_generated-index.md
  ```

  输出的意思是：新决策是“退款申请期限为自支付日起 30 天”，理由是“改为 14 天后期限询问并未减少”；`⚠` 行警告没有考虑过的备选方案，有的话用 `--alternative` 留下；最后三行是重新生成索引和决策笔记的结果。

  旧记录文件一个字都不会变。“已替代”的标记是索引和笔记根据新记录反向加上的。因此历史不会消失，把已被替代的规则当作现行规则引用的错误也会在索引中暴露出来。如果不做新决策、只想收回，就用 `decision withdraw`。
- **决策产生规则时，把它提取为约束。** “期限是 14 天”同时也是说明文档今后必须遵守的规则。如果只放在决策记录里，下一个执行者看不到这条规则。所以智能体在同一个会话里往项目约束列表（`.strata/constraint-registry.yaml`）加一行规则，以决策 id 作为出处，以检查命令作为确认是否遵守的方法（这个检查在第 7 课制作）。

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

  其中规则的意思是“说明文档中的退款期限与决策记录规定的天数（目前 14 天）相同。要改天数，先替代决策”；验证方法是“python3 tests/check_refund_doc.py 以 exit 0 结束”。

  重新生成指引（`wizard.py generate . --apply`，第 3 课的向导）后，这条约束会出现在 `AGENTS.md` 中。从此在这个项目中打开的每个会话，开始时都会读到这条规则。

  ```text
  ## 프로젝트 제약

  `.strata/constraint-registry.yaml` 요약 (1건 active). 범위·근거는 파일에서 읽는다.
  - **CON-shop-docs-001** (blocking) 안내 문서의 환불 기한은 결정 레코드가 정한 일수(지금 14일)와 같다. 일수를 바꾸려면 결정을 먼저 대체한다
  ```

  标题的意思是“项目约束”，下面是 `.strata/constraint-registry.yaml` 的摘要（1 条 active，范围与依据从文件中读取）和上面那条规则。

## 遇到问题时

| 看到的现象 | 要做的事 |
|---|---|
| `⚠ 검토한 대안이 없음` | 这是警告（没有考虑过的备选方案）。如果考虑过备选方案，就用 `--alternative '대안: 진 이유'`（备选方案：落选理由）留下 |
| `미커밋 레코드/인덱스 N건` | （N 个未提交的记录/索引）把记录和索引提交到代码仓库。vault 同步不会提交代码仓库 |
| 智能体把决策只留在对话里就继续往下 | 说“把刚才定的事记成决策”。会话会突然结束，所以决策要当场记录 |
| 不确定这算不算决策 | 以后难以撤回、或会约束其他工作的选择就是决策。函数名之类的局部实现选择不记录 |

## 下一课

[7. 任务与实现](07-task-and-build.md) — 把已反映决策的规格拆成实际工作，逐一附上证据完成。也会看到刚才建立的约束如何跟着进入这些工作。
