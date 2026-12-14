---
title: "7. 任务与实现"
sidebar: { order: 7 }
status: ready   # draft | ready — 只有 ready 页面会公开
translated_from: 96070cb2667a
---

# 7. 任务与实现

## 本课要做的事

经过第 5、6 课，规格和决策都已齐备。现在把它们变成实际工作。`strata.order` 技能把规格拆成**[订单（order）](../../glossary.md)**（一份工作指示）和其中的**任务**（一个执行者一次完成的工作），`strata.build-task` 技能再逐个完成任务。

任务要写得让不了解这段对话的执行者也能不问就执行。所以每个任务都写明要处理的一个层、要改动的文件、要遵守的约束，以及证明完成的命令。学完本课，`docs/refund.md` 会变成常见问题的形式，仓库里也会多出一个确认它的检查脚本。

## 动手试试

```text
> 按规格把工作拆分一下。
```

智能体转到 `strata.order`，因为写完规格之后的技能中，它是第一候选（可以用 `kb skills next strata.spec` 确认）。任务只有两个，处理对象也只有一份说明文档，所以选择**内联模式**——不单独建任务文件，全部写在一个订单文件里。订单文件放在 vault 的 `projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml`。

开始工作前先**认领**订单。认领就是在订单文件里写明“这个订单现在由这台机器上的这个会话在做”。如果其他机器或会话已经占用了它，这条命令就会停下，从而防止两处同时做同一件事的事故。

```sh
$ cd ~/workspace/shop-docs
$ "$STRATA_KIT/.venv/bin/python" "$STRATA_KIT/kb" order claim 2026.12.07-01
```

然后依次交出任务。

```text
> 从 task-01 开始做。
```

## 看到这些就对了

### 订单

这是智能体写的订单文件。要看三处：`acceptance` 是原样搬过来的规格验收标准；`constraints` 里只放了第 6 课提取的约束和触及这项工作的卡片；每个任务都有 `verify`（确认完成的命令）和 `done_when`（视为完成的条件）。

```yaml
order:
  id: "2026.12.07-01"
  title: "환불 안내 문서를 자주 묻는 질문 형식으로 다시 쓰기"
  mode: "inline"
  mode_reason: "태스크 둘, 관심사 하나(환불 안내 문서)라 태스크 파일을 따로 두지 않고 이 파일에 적는다"
  status: "planned"
  spec: "[[projects/shop-docs/planning/refund-2026-12/spec]]"
  decisions:
    - "DEC-2026-12-07-01 — 환불 신청 기한은 결제일부터 14일"
  acceptance:
    - "AC1 문서에 질문 제목(## Q.)이 다섯 개 이상 있다"
    - "AC2 기한 질문의 답이 14일이다"
    # … AC3~AC5 从规格原样复制
  constraints:
    - "CON-shop-docs-001 — 안내 문서의 기한은 결정 레코드의 일수(14일)와 같다"
    - "rec.process.confirm-before-state-change — 커밋 전에 바꿀 파일과 되돌리는 법을 보이고 확인받는다"
    - "rec.verify.evidence-not-impression — 완료는 검사 출력과 종료 코드로 보고한다"
  tasks:
    - id: "task-01"
      title: "검사 — 안내 문서가 AC1–AC5 를 답하는지 확인하는 스크립트"
      layer: "tests"
      depends_on: []
      files: ["tests/check_refund_doc.py"]
      verify: "python3 tests/check_refund_doc.py — 지금 문서에서는 실패(exit 1)해야 한다"
      done_when: "검사가 AC 다섯 개를 각각 이름을 붙여 확인하고, 지금 문서에서 실패한다"
    - id: "task-02"
      title: "문서 — docs/refund.md 를 자주 묻는 질문 형식으로 다시 쓰기"
      layer: "docs"
      depends_on: ["task-01"]
      files: ["docs/refund.md"]
      verify: "python3 tests/check_refund_doc.py — exit 0"
      done_when: "검사가 통과하고, 문서에 시스템 내부 이름이 없다"
```

订单的文字保持教程运行时的韩语。标题的意思是“把退款说明文档改写成常见问题形式”；mode_reason 说“两个任务、一个关注点（退款说明文档），所以不单独建任务文件，写在这个文件里”；约束依次是“说明文档中的期限与决策记录的天数（14 天）相同”“提交前展示要改的文件和回退方法并得到确认”“用检查输出和退出码报告完成”；task-01 是“检查——确认说明文档是否回答了 AC1–AC5 的脚本”，在当前文档上必须失败（exit 1），完成条件是检查逐一点名确认五条 AC 并在当前文档上失败；task-02 是“文档——把 docs/refund.md 改写成常见问题形式”，完成条件是检查通过且文档中没有系统内部名称。

### 认领

这是认领命令的输出。出现最后的 `claimed:` 行，就表示已认领。

```text
vault-git 경고: pull --ff-only 실패 (충돌 또는 오프라인) — 세션은 계속 진행. 수동 확인: git -C ~/workspace/vault status
vault commit: order 2026.12.07-01 claim: <machine>/session-2026-12-07-refund-policy ( 1 file changed, 37 insertions(+))
vault-git 경고: push 실패 (오프라인?) — 다음 동기화 때 재시도됨
claimed: ~/workspace/vault/projects/shop-docs/tasks/2026.12.07/01-refund-faq/_order.yaml
```

订单文件中写入了 `status: "in-progress"` 和 `claimed_by: {machine: <machine>, session: session-2026-12-07-refund-policy, …}`，并且只有这一个文件被提交到 vault。前后两条警告（pull 失败、push 失败）是因为教程用的 vault 没有远程仓库，对认领没有影响（见下文“遇到问题时”）。

### task-01 — 先写会失败的检查

增加行为的工作从会失败的测试开始。智能体编写逐一确认五条验收标准的 `tests/check_refund_doc.py`，在尚未修改的当前文档上运行。

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
FAIL AC1 질문 제목 다섯 개 이상
FAIL AC2 기한 14일
FAIL AC3 다운로드 전후 구분
FAIL AC4 카드 취소·계좌 입금
FAIL AC5 영업일 3일
0/5 통과
exit=1
```

五条标准全部失败。这里就应该失败——如果检查在修改前的文档上也能通过，那它什么都没测试。

### task-02 — 修改文档，用同一个检查确认

智能体重写说明文档后，不改动 task-01 做的检查，原样再运行一次。

```sh
$ python3 tests/check_refund_doc.py; echo "exit=$?"
ok   AC1 질문 제목 다섯 개 이상
ok   AC2 기한 14일
ok   AC3 다운로드 전후 구분
ok   AC4 카드 취소·계좌 입금
ok   AC5 영업일 3일
5/5 통과
exit=0
```

五项依次是“问题标题五个以上”“期限 14 天”“区分下载前后”“刷卡取消 · 汇入账户”“3 个工作日”，`통과` 即“通过”。

这是智能体的完成报告（有省略）。里面有改动的文件、每条约束是否遵守及其依据、过程中做出的判断、未能验证的内容；提交要在得到确认之后进行。

```text
task-02 완료 — docs/refund.md (질문 다섯: 기한 · 디지털 상품 · 카드 · 계좌이체 · 처리 기간)
| 제약 | 지킴 | 근거 |
| CON-shop-docs-001 | 예 | 기한 답이 "결제일부터 14일", 검사 AC2 ok |
| 상태 변경 전 확인 | 예 | 커밋 전에 물음 |
| 증거로 보고 | 예 | 위 검사 출력, exit 0 |
판단: 처음 쓴 판에 "환불은 어디서 신청하나요" 를 넣었다가 뺐습니다 — PRD 에 없는 내용이라 명세 밖의 추가였습니다.
검증하지 못한 것: 없음
커밋할까요? task-01 → tests/check_refund_doc.py, task-02 → docs/refund.md (되돌림: git revert)
```

报告的意思是：“task-02 完成——docs/refund.md（五个问题：期限 · 数字商品 · 刷卡 · 银行转账 · 处理期限）。约束、是否遵守、依据：CON-shop-docs-001 遵守，期限回答为‘自支付日起 14 天’，检查 AC2 ok；修改状态前确认，遵守，提交前已询问；用证据报告，遵守，见上面的检查输出、exit 0。判断：初稿里加过‘在哪里申请退款’，后来删掉了——PRD 里没有这项内容，属于规格之外的添加。未能验证的内容：无。要提交吗？task-01 → tests/check_refund_doc.py，task-02 → docs/refund.md（回退：git revert）”

确认：订单文件中有 `claimed_by`，task-01 的检查起初失败、在 task-02 之后变成 `exit=0`，就对了。

## 发生了什么

- **订单把规格变成工作。** 验收标准从规格原样搬过来；约束则只从项目约束列表和 must 卡片中挑出触及这项工作的放进去。因为执行者读的是自己的任务，而不是整个约束列表。
- **一个任务一个层。** 本教程的配置文件（profile）`core.generic` 没有规定层，所以这里按文件夹（`tests`、`docs`）划分。跨两个层的任务要么拆成两个，要么就地停下。在 Web 课程和 API 课程中，由配置文件规定层，由检查器守住层的边界。
- **验证命令就是完成的定义。** 没有 `verify` 和 `done_when`，就没有办法判定“做完了”。收到这样的任务时，`strata.build-task` 不会猜测，而是写明缺什么并退回。
- **认领是机器之间的锁。** 使用同一个 vault 的其他机器想接这个订单时，会看到它已被占用而停下。订单完成后把 `status` 改为 `done` 来解锁（第 9 课）。
- **规格之外的添加作为判断留下。** 智能体加了又删掉的“在哪里申请”这个问题，会记录在第 9 课交接的“判断过程”中。

## 遇到问题时

| 看到的现象 | 要做的事 |
|---|---|
| `vault-git 경고: pull --ff-only 실패`、`push 실패 (오프라인?)` | （pull/push 失败）vault 没有远程仓库时总会出现。认领和提交已在本地完成。要在多台机器上使用，就给 vault 加上远程仓库。不想同步就用 `--no-sync` |
| `held`（exit 3） | 其他机器或会话占用着这个订单。停下来问人。如果已经商定由你接手，就用 `--force`（之前的持有者会留在 `claimed_by.previous` 中） |
| exit 4 | 订单已经关闭 |
| `claimed_by` 中有 `machine: unknown` | 没有机器别名。完成第 1 课的 `STRATA_ENV` 步骤，然后在新终端中用 `--force` 重新认领 |
| 智能体退回任务 | 会写明文件、约束、验证命令中缺了哪一项。补全订单后再交给它 |

## 下一课

[8. 验证](08-verify.md) — 把刚才看到的“通过”留作可以再次确认的证据文件，并确认这次改动的每个文件都有负责它的规格。
