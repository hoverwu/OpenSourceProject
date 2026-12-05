# A0–A7 验收与回滚

## 1. 验收判据

下表是发布包内的权威定义；完整验收要求 A0–A7 全部有证据。

| ID | 必须验证 |
|---|---|
| A0 | 输入/输出身份、格式和结构 |
| A1 | 源提取 coverage 与 unsupported 清单 |
| A2 | 中间 Schema、语义与引用 |
| A3 | Device / Variable / String / Resource 依赖 |
| A4 | 对象写入、dry-run、冲突、逐项结果、双回读、完整导出、diagnostics |
| A5 | 可编辑性、Save As、关闭重开、修改再保存、持久化 |
| A6 | 编译与离线模拟 |
| A7 | 回归、知识沉淀与 runbook |

`status=PASS` 要求 A0–A7 全 PASS。`acceptance_scope=full` 还要求 `unsupported=[]`。任何失败或无法观测阶段都不得 PASS；部分结果使用 `PARTIAL` 或 `INCONCLUSIVE`。

## 2. Manifest 最小字段

```json
{
  "schema": "cmtp-conversion-manifest/1.0",
  "run_id": "<timestamp>",
  "status": "INCONCLUSIVE",
  "acceptance_scope": "partial",
  "source": {"path": "", "size": 0, "sha256": "", "opened": false},
  "target": {"path": "", "size": 0, "sha256": "", "hmi_model": null, "ebx_version": null},
  "tools": {"python": "", "converter": "", "ebx": ""},
  "stages": [],
  "unsupported": [],
  "rollback": {"required": true, "snapshot": null, "steps": [], "verified": false}
}
```

Evidence 至少记录 `path / size / sha256 / kind`；Check 至少记录 `name / status / expected / actual`。

## 3. A5 可编辑性与持久化

仅在当前会话拥有的一次性工程执行：

1. Save As 到新的 `.ebxprj`；
2. 确认文件存在、非零、结构可读、hash 已记录；
3. 关闭 EBX；
4. 从磁盘重开；
5. 修改一个非破坏性属性并保存；
6. 再次关闭、重开；
7. 独立回读确认修改仍存在；
8. 对源文件、受保护工程和实验副本重新计算 hash。

文件存在、hash 改变、Save As 返回 ok 或进程启动都不能单独证明持久化。2026-12-02 实测：`importScreenView` 的 `IMPORT_OK` 只代表当前内存工程写入成功；结果中的 `save_required=true` / `project_file_written=false` 必须被视为未完成落盘，直到 Ctrl+S/Save As 后关闭重开并再次回读。synthetic marker 转换即使持久化成功也只能报 `PARTIAL`，不能报 full PASS。

2026-12-04 补充：154 对象整页视觉重建工程 `fullpage-v3.ebxprj` 已完成上述闭环（Save As → hash 变化 → 关闭 → 从磁盘重开 → `getViewByScreenName` / `exportScreenView` 双回读 154/154 零差异 → 截图确认深色主题与文字可读 → `picture:null` 保留）。这证明的是**视觉重建对象的可编辑性与持久化**，不证明源对象模型、地址绑定或事件被恢复；A3 仍 BLOCKED、A6 仍 INCONCLUSIVE、整体仍 PARTIAL。

## 4. A6 编译与离线模拟

- 编译必须保存有效证据，例如 observed busy 或两次有效计数/网格快照变化；`progress_seen=false` 不能自动判成功。
- 编译错误大于 0 即失败；只有 warning 不判失败。
- 离线模拟只证明本地仿真启动，不证明真实 HMI/PLC、完整地址、动画周期或宏触发正确。
- 宏 startup/periodic/interlock 元数据保真未验证时，明确列入 unsupported。
- 未获授权不得连接真实设备。

## 5. UI 独占与一次性工程

- 操作前如果工作区提供 `coordination/EBX-UI-LOCK.md`，读取并确认当前唯一操作者；锁是协调记录，不是实时进程证明。
- 同时重核 EBX 进程、窗口标题、响应状态、当前工程路径、Socket registry/port、未保存状态与弹窗。
- 同一时间只有一个 UI 操作者。
- 只对当前会话新建的一次性工程使用 `discard_unsaved=true`。
- 不关闭、聚焦或控制其他会话的 EBX 实例。
- 交接必须写明当前工程/Screen、未保存/未编译状态、最后成功、最后失败、下一步与回滚方式。

## 6. 回滚

写入前：

- 建立源/目标快照与 SHA-256；
- 保存当前工程和受影响实体的 before 状态；
- 为每批 changeset 记录 before/after 与逐项结果；
- 优先准备可验证的 reverse patch。

失败后：

1. 停止后续批次；
2. 保留全部失败证据，不删除工程或实验目录；
3. 仅在自有一次性工程执行 reverse patch；
4. 重新回读、完整导出并读取 diagnostics；
5. 比较 before/after；
6. 回滚不可验证则保持 `INCONCLUSIVE`。

`remove_entity` 不等于恢复导入前状态。禁止回滚受保护工程或覆盖源文件。

## 7. 窄回归与知识回写

只运行：

```bash
"$PYTHON" -B -X utf8 -m unittest discover -s tools -p "test_ebx_*.py"
"$PYTHON" -B -X utf8 -m unittest discover -s tools -p "test_validate_*.py"
```

禁止完整 `test_*.py` discovery，因为部分测试会执行 UIA。

2026-12-05 本地实测：EBX 104/104 + validator 19/19 PASS；发布包不带 `out/`，其中 4 项实时 Schema 测试自动跳过（100 通过 + 4 跳过）。更早的 86/86、4/4、79/79 都是历史值。每次接手重新运行并记录实际计数。

新发现写入编号知识库和 runbook；证据保留原始路径，不把推断写成事实。不得修改受保护工程或历史发布副本。

多画面工程用 `scripts/batch_import.py` 汇总逐画面导入证据，用 `scripts/verify_reopen.py` 汇总重开双回读；任一画面失败即整体失败，不得只报告成功画面。
