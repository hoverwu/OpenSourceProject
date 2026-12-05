# 工具链与环境

## 权威实现（仓库内）

| 文件 | 用途 |
|---|---|
| `tools/ebx_native_codegen.py` | `ebx-screen/1.0` → native Screen View archive；Schema、冲突、dry-run、导入、双回读 |
| `tools/validate_screen_json.py` | 中间格式自洽校验 |
| `tools/ebx_native_patch.py` | 既有画面属性/事件/增删与回滚 |
| `tools/ebx_native_reuse.py` | 单屏克隆与查询 |
| `tools/ebx_ai_socket.py` | loopback NDJSON Socket 客户端与端口发现 |
| `ebx_mcp_server.py` | 自制 MCP 工具；`ebx_native_import` / `ebx_save_as` 等 |
| `coordination/schemas/cmtp-intermediate-1.0.schema.json` | 源侧中间模型契约 |

技能内脚本只调用这些权威工具，不复制其逻辑。调用时通过 `--tools-dir` 指向仓库 `tools` 目录。

## Python 环境

使用 Python 3.10+ 且已安装 `requirements.txt` 中依赖的环境，例如仓库 `.venv`：

```text
<venv>/Scripts/python.exe        # Windows
<venv>/bin/python                # Linux / macOS
```

不要为新依赖临时安装环境。若 `jsonschema` 缺失，codegen 会返回 `SCHEMA_VALIDATOR_UNAVAILABLE`，此时停止而不是跳过校验。

`scripts/setup_strings.py` 通过 `AGENT_DESKTOP` 环境变量定位 agent-desktop；未设置时使用 PATH 中的 `agent-desktop`。

## 常用命令

```bash
PY="<venv>/Scripts/python.exe"
SKILL="<skill-directory>"
TOOLS="<repo>/tools"
RUN="<run-directory>"

"$PY" "$SKILL/scripts/source_inventory.py" --source "<source.cmtp>" --pdf "<source.pdf>" \
  --pdf-page 1 --render-png "$RUN/baseline.png" --output "$RUN/source-inventory.json"

"$PY" "$SKILL/scripts/build_screen_from_spec.py" --spec "$RUN/specs/spec.json" \
  --output-dir "$RUN/screens" --force

"$PY" "$TOOLS/validate_screen_json.py" "$RUN/screens/<name>.screen.json"

"$PY" "$SKILL/scripts/batch_import.py" --screens "$RUN/screens/<name>.screen.json" \
  --archives-dir "$RUN/archives" --evidence-root "$RUN/evidence" \
  --tools-dir "$TOOLS" --port <rediscovered-port> --python "$PY" --dry-run

"$PY" "$SKILL/scripts/verify_reopen.py" --config "$RUN/verify-config.json"
```

## Socket 与 UI

- 端口每次重新发现：`"$PY" "$TOOLS/ebx_ai_socket.py" list`。
- 历史端口只是快照，不可硬编码。
- 操作 EBX / UIA / 鼠标 / 键盘前，如果工作区提供 `coordination/EBX-UI-LOCK.md`，读取并确认当前唯一操作者；否则自行保证同一时刻只有一个操作者。
- `importScreenView` 只写内存；真实导入返回 `save_required=true` / `project_file_written=false`，必须 Save As 或 Ctrl+S 后关闭重开再回读。

## 规范化约定（0.2.6+）

- `rotation` → `"Ndeg"`；
- `fontSize` → `"Npx"`；
- 颜色 → `#RRGGBBAA`；
- `TextInput` 纯文字 → `picture:null`；
- Schema 响应 → 解包 `result` 后校验。

## 窄回归

只运行以下窄套件，禁止完整 `test_*.py` discovery（部分测试会触发 UIA）：

```bash
cd "<repo>"
PYTHONPATH="<repo>;<repo>/tools" "$PY" -m unittest discover -s "<repo>/tools" -t "<repo>/tools" -p "test_ebx_*.py"
PYTHONPATH="<repo>;<repo>/tools" "$PY" -m unittest discover -s "<repo>/tools" -t "<repo>/tools" -p "test_validate_*.py"
```

2026-12-05 实测 104/104（EBX；其中 4 项实时 Schema 测试需本机快照，发布包无 `out/` 时自动跳过）+ 19/19（validator）PASS。每次接手重新运行，不沿用旧计数。

## 版本轨迹

- `ebx_native_codegen.py` 0.2.2 rotation；0.2.3 save-required；0.2.4/0.2.5 fontSize；0.2.6 TextInput `picture:null` 与回读核对。
- `ebx_mcp_server.py` 0.6.1 save-required；0.6.2 Schema 解包、内联文字、颜色与规范化口径。
