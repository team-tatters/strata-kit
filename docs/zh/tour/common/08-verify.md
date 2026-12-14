---
title: "8. 验证"
sidebar: { order: 8 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 214c6a448fe3
---

# 8. 验证

## 本课要做的事

第 7 课里检查以 `exit=0` 通过了。但这并不意味着可以马上说“全部完成”。本课要看的是：面对“做完了吗？”这个问题，
`strata.verify` 技能如何用证据作答。它确认两件事。

- **证据是否仍然有效。** 把检查结果留作**证据文件**，再比较此后文件有没有变化。
- **每个改动的文件是否都有负责它的规格。** 运行**覆盖率门禁**（把改动的文件与负责该文件的规格对照起来的检查）。
  结果会出现一个没有负责规格的文件，然后通过编写规格把它补上。

学完本课，你就能读懂智能体的“完成”报告是由哪些证据构成的。

## 动手试试

```text
> 做完了吗？
```

智能体在回答“完成了”之前，会先转到 `strata.verify`。它先用**记录器**（`verify_evidence.py record`）重新运行第 7 课的检查。
记录器原样执行命令，把退出码、输出的末尾部分，以及所涉及文件的内容哈希（根据文件内容计算出的指纹）写入
`.strata/local/verify/<会话>.yaml`。接着用 `check` 看这份证据与当前文件是否吻合。

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" record \
    --files docs/refund.md tests/check_refund_doc.py -- python3 tests/check_refund_doc.py
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/verify_evidence.py" check
```

然后查看每个改动的文件是否都有负责的规格。门禁读取 vault 的检索索引，所以先重建索引。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" build-index --project shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage-gate --project-dir .
```

## 看到这些就对了

### 证据

这是 `record` 的输出。第一行是证据文件的位置和退出码，下面是检查的原样输出。

```text
evidence: ~/workspace/shop-docs/.strata/local/verify/session-2026-12-07-refund-policy.yaml (exit 0)
ok   AC1 질문 제목 다섯 개 이상
…
5/5 통과
```

`check` 的输出只有一行。

```text
passed · fresh · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`passed · fresh` 表示检查已通过，并且记录之后那些文件没有变化。试着在 `docs/refund.md` 末尾追加一行，再运行一次 `check`，
就会提示证据已过时（退出码 1）。

```text
passed · stale: docs/refund.md · 2026-12-07T13:46:53+00:00 · python3 tests/check_refund_doc.py
```

`stale` 后面会列出哪个文件变了。删掉追加的那一行，内容哈希又与记录一致，就会重新变成 `fresh`。如果你确实修改了文件，
就用 `record` 重新运行检查。证据是否过时按内容判定，而不是按提交判定——只是提交并不会让它过时，内容变了才会。

### 覆盖率门禁——第一次

这是索引构建的末尾部分（`검증: 경고 0 / 에러 0`，意为“验证：警告 0 / 错误 0”）。只要错误为 0 就可以。

```text
  검증: 경고 0 / 에러 0
```

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 1 · 후보 0 · 새 명세 필요 1
  새 명세 필요 — tests/check_refund_doc.py 1
  변경 파일 21 · 소유 명세 0 · 미소유 소스 1 · 유도 노드 0
  WARN[advisory]: 미소유 표면 1건 (소유 명세 없음): tests/check_refund_doc.py — 명세 생성 또는 covers 확장
```

这是门禁的第一次结果。要看的是 `새 명세 필요`（需要新规格）这一行：今天改动的源文件中，`tests/check_refund_doc.py`
没有负责它的规格。第 5 课差异清单里记下的“没有负责的规格”在这里显现出来了。`WARN[advisory]` 是只提示、不阻止工作的等级
（[检查与等级](../../concepts/grades-and-checks.md)）。

### 编写负责的规格

智能体用 `strata.kb-update` 技能把一份**[现状规格](../../glossary.md)**（记录当前实际做成的样子的知识文档）写入 vault。
头部信息里的 `covers` 字段是这份规格负责的路径。只有其中包含 `tests/`，门禁才能找到上面那个文件的归属。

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

文件位置是 `projects/shop-docs/knowledge-base/domain/refund-guide.md`，正文用表格写出每个问题的答案和依据（决策、PRD 规则）。
规划一侧也把 `prd.md`、`spec.md` 的 `implementation` 块改为 `status: implemented`、
`spec: knowledge-base/domain/refund-guide.md`，写明该规划已按这份规格实现。然后重建索引，再运行一次门禁。
这次应当出现 `명세 없는 변경 코드 0`（没有规格的改动代码 0）。

```text
커버리지 게이트 — shop-docs (since 2026-12-07)
  명세 없는 변경 코드 0 · 후보 0
  변경 파일 21 · 소유 명세 1 · 미소유 소스 0 · 유도 노드 1
  소유: [[refund-guide]] refund — 갱신됨 (updated 2026-12-07)
  WARN[advisory]: nodes 누락: refund — 세션 frontmatter nodes 에 추가
```

剩下的警告意思是“请在本会话的交接里写上主题节点 `refund`”，第 9 课的交接会把它补上。你也可以直接查询每个文件归谁负责。
结果显示两个文件都由刚写好的规格负责。

```sh
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" coverage resolve docs/refund.md tests/check_refund_doc.py
docs/refund.md
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:docs/]  updated=2026-12-07
tests/check_refund_doc.py
  refund                               projects/shop-docs/knowledge-base/domain/refund-guide.md  [paths:tests/]  updated=2026-12-07
```

### 智能体的回答

智能体把确认过的每一项连同作为依据的命令和结果列成表格，最后以能否继续推进（go）的判定结束回答。表格的意思是：
验收标准经证据检查已验证，负责的规格经门禁已验证，决策记录的提交已验证；剩下的一项——在新上下文中检查规划包——
作为进行中事项留在交接里。

```text
| 항목 | 증거 | 상태 |
| AC1–AC5 | verify_evidence check: passed · fresh · python3 tests/check_refund_doc.py | 검증됨 |
| 바뀐 파일의 소유 명세 | coverage-gate: 명세 없는 변경 코드 0 | 검증됨 |
| 결정 레코드 커밋 | decision check-uncommitted: 미커밋 없음 | 검증됨 |
진행 가능(go). 남은 것: 기획 묶음의 새 컨텍스트 검사 — 핸드오프에 진행 중으로 남깁니다.
```

确认：`check` 显示 `passed · fresh`，门禁显示 `명세 없는 변경 코드 0`，智能体的回答以依据表和能否推进的判定结束，就算完成。

## 发生了什么

- **证据在运行时留下，在声称完成时比对。** 如果之后文件变了，“刚才通过了”就成了假话。`check` 用内容哈希捕捉这期间的变化。
  证据文件在[上下文压缩](../../glossary.md)（应用缩短长对话）之后的同一会话会读，下一个会话也会读。
- **证据必须是已提交的测试。** 运行一次就丢掉的命令只是手动确认。所以第 7 课把检查脚本做成任务放进了仓库。
  只有一次性确认的项目算“未验证”，判定为不能推进。
- **改动的代码必须有一份负责它的文档。** 这是 must 卡片（本项目必须遵守的规则）`rec.kb.covers-owner` 规定的。
  规格用 `covers` 认领了路径，以后该路径变化时，门禁才能提示“需要修改这份规格”。没有负责的规格，改动的代码就会在无人察觉中与文档渐行渐远。
- **规划、规格、代码连成了一体。** PRD 的 `implementation.spec` 指向规格，规格的 `covers` 指向文件。
  所以可以从改动的文件出发，沿着这条链回溯到规划。
- 如果你想问的不是某个任务，而是“strata 在这个项目里运转得正常吗”，就用
  `"$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/tools/doctor.py" .`。这是只读的检查，会把结果分成阻止项、需要理由的项和参考项来展示。

## 遇到问题时

| 看到的内容 | 怎么做 |
|---|---|
| `stale: <文件>` | 该文件在记录之后变了。用 `record` 重新运行检查 |
| `failed` 或没有证据（exit 2） | 有失败项就不能推进。修好后用 `record` 重新运行 |
| `covers.paths 파일 단위 금지: '…'` | `covers.paths` 里写的是文件夹而不是文件（`tests/`）。只想认领一个文件时，写上包含它的文件夹，或使用 `symbols` |
| 索引构建中出现 `W …: type 'planning' 에 '…' 필드 필수` 或 `E …: status '…' 는 허용 집합 밖` | 规划文档的头部缺少必需的字段，或者状态值不对。规划文档的状态是 `requested`·`planned`·`in-progress`·`on-hold`·`realized`·`archived` 之一 |
| `명세 없는 변경 코드 N` 不为 0 | 编写负责该路径的规格（`strata.kb-update`），或扩大已有规格的 `covers` |

## 下一课

[9. 交接](09-handoff.md)——验证也已完成，接下来把今天做了什么、还剩什么留成下一个会话能读的记录，然后关闭会话。
