# 多画面与批量流水线

本 Skill 不绑定任何单一画面。所有画面都走同一套 spec → 中间 JSON → native archive → 导入 → 回读闭环。

## 画面清单来源

按可信度排序：

1. 源工程解析出的 Screen 列表（若已有可靠解析器）；
2. EBPro 画面树 UIA 只读观察；
3. PDF 导出页序与标题；
4. 用户给出的画面清单。

记录每个画面名、来源、尺寸和证据路径。无法确认的画面不要生成。

## 命名与冲突

- 目标画面名必须唯一。实测：对工程中已存在的画面重导入，dry-run/导入会直接报 `IMPORT_CONFLICT`（"目标画面名已存在或归档含冲突；未执行导入"），不是静默创建 `(2)` 副本；错误信息建议转 `ebx_native_patch_apply` 修改既有画面。
- 批量导入前先跑 conflict 检测；`has_conflicts=true` 停止，转既有画面 patch 路线或改名。
- 视觉重建画面名建议带后缀（如 `_视觉重建`），避免与既有工程画面冲突。

## 迭代与重导入

- 每一轮真实导入都应从**干净的一次性基底工程**开始：重开基底工程（丢弃未保存修改即可撤销上一轮失败导入），而不是在已含同名画面的工程上反复导入。
- 画面引用 `String://Project:ID[n]` 时，String 资源必须在该轮导入前存在于**当前打开的工程**里；换基底工程后要用 `scripts/setup_strings.py`（或等价流程）重新创建，否则导入门禁报 `unresolved_references`。
- 导入只写内存；失败轮次用「重开基底工程 + `discard_unsaved=True`」丢弃，不落盘污染。

## 批量顺序

1. `source_inventory.py` 记录源/PDF 身份；
2. 为所有画面写一份多画面 spec（`screens: [...]`）或每画面单独 spec；
3. `build_screen_from_spec.py --output-dir` 一次生成所有中间 JSON；
4. 对每个中间 JSON 运行 `validate_screen_json.py`；
5. `batch_import.py --dry-run` 全量校验；
6. `batch_import.py` 全量导入；每画面独立证据目录；
7. Save As / Ctrl+S 落盘；
8. 关闭并从磁盘重开；
9. `verify_reopen.py` 对所有画面双回读；
10. 逐画面截图并与基线对比；
11. 写 manifest 与结果报告。

`batch_import.py` 不做 UI 操作、不落盘、不关闭工程；它只调用权威 codegen。UI 锁、一次性工程、Socket 端口发现仍由调用方负责。

## 导航与窗口

- 视觉重建不能凭外观创建 `switch_screen`；把目标写入 `comment`，并列入 `unsupported`。
- 只有 `source_backed` 且具备 String 资源与源事件证据时，才允许 `button + action` 映射到真实 `Button + task`。
- 当前生成器只写单 Screen、`root` layer、`body.windows=[]`；公共窗口/重迭窗口/模板仍 unsupported。
- 多画面之间不要复用 `id`；`name` 在单个画面内唯一即可，但跨画面重名会让证据难读，建议全局唯一。

## 失败处理

- 任一画面 dry-run 失败：停止，不继续导入后续画面；修复 spec 后从该画面重跑。
- 任一画面导入后双回读失败：保留证据，不删除工程；按 `acceptance-and-rollback.md` 回滚或使用新一次性工程重来。
- 端口/工程/Socket 每次重新发现；历史端口只作快照，不得硬编码。

## 重开验证的 UI 注意（2026-12-05 实测）

- EBX 左侧画面树面板可视高度有限；导入的新画面排在列表末尾时可能**不可见**，`ebx_screen_open` 按 UIA 可见行匹配会误报“画面不存在”。先用 Socket `getProjectView` 确认画面已存在，再把鼠标放在树行上滚轮下滚后重试。
- 滚轮落在页签条上会切走子页签（如 画面→窗口）；滚轮必须落在树**行**上。
- 左侧「检视」「自定义模板」等折叠面板可点击标题折叠腾出空间。

## 证据结构

```text
<run>/
  source-inventory.json
  specs/<name>.spec.json
  screens/<name>.screen.json
  archives/<name>.native.json
  evidence/
    01-<name>/dryrun...  import...
    02-<name>/...
    batch-summary.json
  ebx-output/<project>.ebxprj
  reopen-verification/
    <name>.readback.json
    <name>.export.json
    reopen-summary.json
  CONVERSION-RESULT.md
  conversion-manifest.json
```
