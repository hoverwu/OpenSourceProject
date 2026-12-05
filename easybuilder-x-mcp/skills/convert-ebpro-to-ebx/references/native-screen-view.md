# EBX Screen View JSON 路线

## 1. 技术形态

- EBX Screen View 是本地 loopback NDJSON Socket；每个 TCP 连接处理一个请求。
- 请求信封：`schema_version: "1.4"`。
- native archive header：`schemaVersion: "1.1"`。
- 本地中间 Screen 格式：`ebx-screen/1.0`，不是 EBX 工程文件格式。
- 仓库 authoritative 实现：`tools/ebx_native_codegen.py`、`tools/ebx_native_reuse.py`、`tools/ebx_native_patch.py`。

不得直接构造或修改 `.ebxprj` 二进制。

## 2. 当前生成器覆盖

| 中间对象 | EBX 类型 | 当前支持 |
|---|---|---|
| `static_text` | `Text` | 文字、几何；`text` 只接受 `String://...:ID[n]`，无 String 资源时不可用 |
| `text_input` | `TextInput` | **内联字面文本**；几何、fill/border/fontColor/fontSize/fontBold/alignment；自动设 `picture:null` |
| `numeric_display` | `Numeric` | 几何、只读/读写值属性、Variable 引用 |
| `indicator` | `Lamp` | 几何、Variable 引用；**支持原生状态数组**（见 §3a） |
| `button` | `Button` | 几何、文字、`switch_screen` |
| `rectangle` | `Rectangle` | 几何、frameColor/fill/style/frameRadius/rotation/visible/pinned/comment；仅离线 Schema/生成/patch/回读验证 |
| `ellipse` | `Ellipse` | 与 Rectangle 共用形状属性，但不支持 frameRadius；仅离线 Schema/生成/patch/回读验证 |

边界：

- 只生成一个 Screen。
- 只有 `root` layer，`body.windows=[]`。
- Button 只接受 `switch_screen`。
- 不创建 Device、Variable、String、Resource 或 native address binding。
- 不覆盖输入选择器、Trend、Alarm、Recipe、动画、其他 Shape/Picture、Composite 或 Custom Model。
- 这些是本地生成器限制，不是 EBX 产品能力声明。

## 3. 依赖前置

按以下顺序准备并独立回读：

1. Device；
2. Variable；
3. String；
4. Resource。

`Text.text` / `Button.text` 使用 String Library URI；`Numeric` / `Lamp` 使用 Variable URI。`tags[].address` 只是源侧标签，不会创建 native binding。未解析引用即使允许导入，也可能阻断编译。

没有 String 资源表时，视觉重建用 `TextInput.text` 承载内联字面文本。注意 `TextInput` 默认带 `Picture://System::System Input Box - Ribbon` 浅色输入盒底图；浅色字会不可见。生成器 0.2.6 起对未显式提供 `picture` 的 `TextInput` 输出 `picture:null`，重开回读确认可保留。

## 3a. 状态数组（EBPro S0/S1/S2 → EBX Lamp 状态）

EBPro「常用」页签的状态选择器（S0/S1/S2/…）允许同一控件在不同状态下取不同颜色/文字。实测迁移规则（全部经实弹导入 + 双回读 + 关闭重开验证）：

| EBX 能力 | 实测结论 |
|---|---|
| `Lamp`（`indicator` + `state_count`）的 `fill` / `fontColor` 密集状态数组 | ✅ 支持；回读保留 |
| `Lamp.text` 状态数组 | ✅ 支持，但每项必须是 `String://Project:ID[n]` 资源引用，内联文字被拒 |
| `TextInput` 任何状态数组 | ❌ 冲突检查拒绝 `states_count_mismatch` |
| `Switch.readValue`（`readWriteValueSeparated=false` 时） | ❌ `property_inactive`；不要对状态化对象输出 `readValue` |
| 全等密集数组 | EBX 回读折叠为标量；生成器把全等数组标量化输出以避免回读误判 |

中间格式约定（`ebx-screen/1.0`）：

```json
{
  "type": "indicator", "ebx_kind": "指示灯",
  "state_count": 3,
  "fill_states":  ["#7C7E8CFF", "#24B877FF", "#E23B4BFF"],
  "font_color_states": ["#9FB2C4FF", "#24B877FF", "#E23B4BFF"],
  "text_states": ["String://Project:ID[2]", "String://Project:ID[0]", "String://Project:ID[1]"]
}
```

- `state_count` 为 1..256 整数；三个 `_states` 数组长度都必须等于 `state_count`；`text_states` 每项必须匹配 `^String://.+:ID\[[0-9]+\]$`。
- 引用的 String ID 必须在导入前就存在于目标工程；否则导入门禁报 `unresolved_references`。用 `scripts/setup_strings.py`（或等价 UI 流程）先建字符串。
- 状态停止规则：逐状态截图做整页 diff；若状态 S(n+1) 与 S(n) 页面级零差异，其后状态不再迁移。EBPro 是设计态预览；EBX 无法按状态预览整页，逐状态正确性以回读数据为准。
- `TextInput`（纯文本类）无法带状态数组：只保留单一文本，把逐状态文字写进 `comment` 并列入 `unsupported`。

## 4. 固定操作顺序

```text
getScreenViewJsonSchema
  → live Schema validation
  → detectImportConflicts
  → stop if conflicts
  → dry-run
  → importScreenView
  → strict import gate
  → getViewByScreenName
  → exportScreenView
  → getDiagnostics
  → dual readback comparison
```

- 同一 Screen 名重导入报 `IMPORT_CONFLICT`，不会静默覆盖或创建 `(2)` 副本；迭代改用干净基底工程或转 patch 路线。
- changeset 非原子；部分写入必须记录并准备手工清理。
- `remove_entity` 只能删除实体，不能自动恢复导入前状态。
- geometry patch 值必须是 JSON 字符串，例如 `"40"`。
- `getScreenViewJsonSchema` 的 Socket 响应外层是 `{"ok":...,"result":<schema>}`；必须先取 `result` 再交给 `jsonschema`，否则外层字段会让 Schema 校验假通过。
- 原生 `rotation` 虽接受整数或 `"Ndeg"` 字符串，但 `importScreenView` 回读会规范化为 `"Ndeg"`；`ebx_native_codegen.py` 已从 0.2.2 起把 `ebx-screen/1.0` 的整数 rotation 转成 `"Ndeg"`，否则导入成功但 `verify_readback` 会因 `0` vs `"0deg"` 误判失败。
- 同理 `fontSize` 回读规范化为 `"Npx"`；生成器 0.2.5 起直接输出 `"Npx"`，避免双回读误判。
- 颜色格式是 `#RRGGBBAA`（alpha 在末两位），不是 `#AARRGGBB`；写反会把深色面板渲染成红色。
- `importScreenView` 只写当前工程内存，不落盘 `.ebxprj`。真实导入结果含 `save_required=true` 与 `project_file_written=false`；必须调用 `ebx_save_as` 或 Ctrl+S 保存，关闭重开后再做 `getViewByScreenName` / `exportScreenView` 持久化回读。
- 当源侧只有「检视」叠加层标签时，可用 `Rectangle.comment` 承载标签做 synthetic marker 转换；几何必须标为合成，manifest 必须 `acceptance_scope=partial`，不得把 marker 当作真实对象类型或 Variable 绑定。

## 5. 严格导入门禁

`import_succeeded()` 的最低充分条件是：

```python
imported["success"] is True
changeset["all_ok"] is True
isinstance(changeset["per_operation"], list)
len(changeset["per_operation"]) > 0
all(operation["success"] is True for operation in operations)
all(explicit_reference_fields_are_empty_lists(...))
```

检查 imported、changeset 和每个 operation 三层：

- `unresolved_references`
- `missing_references`

字段不存在可接受；字段存在时必须是真实空列表。`None`、字典、字符串、非空列表或缺失操作均拒绝。

## 6. 操作数边界

历史真实 import 的 `per_operation` 曾包含 53、50、47、37、258、774 条。53 条案例中有 9 个命名创建和 44 个匿名记录。匿名记录形如：

```json
{
  "created_entity_name": "",
  "created_instance_name": "",
  "error_code": "",
  "message": "",
  "success": true,
  "unresolved_references": []
}
```

因此：

- 操作数不是对象数，也不是 Screen 数。
- `error_code:null` 不证明零操作或成功。
- `all_ok=true` 不证明引用已解析，也不证明回读一致。
- 真实响应没有 `operation_count / expected_count / total_operations`。
- Screen View 的 expected-operation-count contract 未找到。
- 精确总数和完整额外操作检测保持 `INCONCLUSIVE`。
- patch 可以精确计数，因为 native operation list 由 patch 自己构造；不能把该契约外推到 import。

## 7. 回读验证范围

当前 `verify_readback()` 至少核对：

- Screen name；
- 对象 name / type；
- x / y / width / height；
- text / readOnly / readValue / value；
- Rectangle/Ellipse 的 frameColor / fill / style / rotation / visible / pinned / comment，以及 Rectangle 的 frameRadius；
- 0.2.6 起还核对 TextInput 的 fontColor / fontSize / fontBold / border / alignment / picture；
- 期望事件。

局限：

- 只比较选定属性，不是完整语义等价。
- 忽略 EBX 默认新增事件。
- name 字典会折叠重名。
- 计数是字典大小，不是原始列表长度。
- 不验证 Screen 尺寸、全部 layer、条件、全部依赖和大多数 family 属性。
- 完整 export 与主回读是两道独立门禁。

新增对象家族时必须同步 validator、生成器、patch、回读和测试。

## 8. 命令与证据

离线生成 archive，不连接 Socket：

```bash
"$PYTHON" -B -X utf8 tools/ebx_native_codegen.py \
  "<screen.json>" --output "<archive.native.json>" \
  --screen "<name>" --screens "<existing-names>"
```

经 UI 锁、一次性工程和端点重核后，dry-run：

```bash
"$PYTHON" -B -X utf8 tools/ebx_native_codegen.py \
  "<screen.json>" --import --dry-run --port <verified-port> \
  --evidence-dir "<run>/dryrun-evidence"
```

dry-run 保存 Schema、conflict 等证据；`import:null` 是预期值。真实导入使用新的证据目录，避免覆盖 dry-run：

```bash
"$PYTHON" -B -X utf8 tools/ebx_native_codegen.py \
  "<screen.json>" --import --port <verified-port> \
  --evidence-dir "<run>/import-evidence"
```

退出码：0 成功；1 门禁或回读失败；2 输入/文件错误。不要把 mock fixture 输出当作真实 EBX import 证据。

多画面批量场景使用本 Skill 的 `scripts/batch_import.py` 与 `scripts/verify_reopen.py`；它们只调用上述权威工具，不复制导入逻辑，详见 `multi-screen-workflow.md`。
