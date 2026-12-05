# EBPro → EBX 转换结果

- 运行 ID：`<YYYYMMDD-HHMMSS>`
- 完成时间：`<ISO-8601-with-offset>`
- 结论：`PASS | PARTIAL | INCONCLUSIVE | FAIL`
- 口径：`source_backed | visual_reconstruction | marker`；`source_model_blocked=<true|false>`

## 1. 身份与指纹

| 项目 | 值 |
|---|---|
| 源工程 | `<path>`，<size> B，SHA-256 `<hash>` |
| 视觉基线 | `<path>`，SHA-256 `<hash>` |
| 目标工程 | `<path>`，<size> B，SHA-256 `<hash>` |
| 画面清单 | `<name1>, <name2>, ...` |

## 2. 交付内容

逐画面列出对象数量、覆盖区域与未覆盖区域。

## 3. 严格门禁证据

| 门禁 | 结果 | 证据路径 |
|---|---|---|
| 中间格式校验 | | |
| 实时 Schema 校验 | | |
| 冲突检测 | | |
| dry-run | | |
| 真实导入 | | |
| 主回读 + 完整导出回读 | | |
| Save As 落盘 | | |
| 关闭重开双回读 | | |
| 重开截图 | | |
| 窄回归 | | |

## 4. 本轮发现与修复

按现象 → 根因 → 修复 → 证据记录。

## 5. 限制与 unsupported

逐条写明未恢复的源语义、依赖、事件、绑定、编译与模拟状态。

## 6. 复跑

```bash
PY="<python-with-jsonschema>"
SKILL="<skill-directory>"
TOOLS="<repo-tools-directory>"
"$PY" "$SKILL/scripts/source_inventory.py" --source "<source>" --pdf "<pdf>" --output "<run>/source-inventory.json"
"$PY" "$SKILL/scripts/build_screen_from_spec.py" --spec "<spec>" --output-dir "<run>/screens" --force
"$PY" "$SKILL/scripts/batch_import.py" --screens <screen-jsons> --archives-dir "<run>/archives" \
  --evidence-root "<run>/evidence" --tools-dir "$TOOLS" --port <rediscovered-port> --python "$PY"
"$PY" "$SKILL/scripts/verify_reopen.py" --config "<run>/verify-config.json"
```

复跑前必须重新获取 UI 锁、重核进程与 Socket，并使用新证据目录。
