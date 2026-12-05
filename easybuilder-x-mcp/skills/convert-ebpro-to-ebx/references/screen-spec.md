# ebx-screen-spec/1.0 契约

本格式与具体工程、具体画面无关，只描述“要在 EBX 上生成什么”。`scripts/build_screen_from_spec.py` 把它转换为 `ebx-screen/1.0`，再交给 `tools/ebx_native_codegen.py`。

## 顶层

```json
{
  "schema": "ebx-screen-spec/1.0",
  "claim": "visual_reconstruction | source_backed | marker",
  "baseline": {"kind": "pdf", "path": "...", "page": 1, "logical_size": [1024, 600], "sha256": "..."},
  "tags": [],
  "used_tags": [],
  "screen": { "name": "...", "width": 1024, "height": 600, "elements": [...] }
}
```

- 单画面用 `screen`；多画面用 `screens: [ ... ]`，二者不可同时出现。
- `claim` 决定可信范围，默认 `visual_reconstruction`：
  - `source_backed`：对象类型、几何、文字、绑定和事件都有机器可读源证据；
  - `visual_reconstruction`：几何与文字来自 PDF/截图渲染基线，非源对象模型；
  - `marker`：只有「检视」叠加层标签，几何合成。
- `baseline` 只是来源记录，不参与生成；必须记录哈希以便复核。
- `tags` 原样透传；`used_tags` 默认从元素 `tag` 汇总。

## screen

- `name`：目标 EBX 画面名，必须唯一；重名导入报 `IMPORT_CONFLICT`，不会覆盖或创建副本。
- `width` / `height`：正整数，必须与目标工程画面尺寸一致。
- `elements`：非空数组；`id` 与 `name` 均不得重复；几何必须落在画面范围内。

## element 类型映射

| spec `type` | 中间类型 | 必填 | 说明 |
|---|---|---|---|
| `rectangle` | `rectangle` | 几何 | 底板、面板、分隔线；用 `fill` / `frame_color` / `style` / `frame_radius` / `rotation` |
| `ellipse` | `ellipse` | 几何 | 不接受 `frame_radius` |
| `text` | `text_input` | `text` | 内联字面文字；**不要**用 `static_text`，因为 `Text.text` 只接受 String 资源引用 |
| `button` | `text_input` | `text` | 无 `action` 时是视觉按钮；带 `action` 时必须 `claim=source_backed` 且提供 `text_ref`，映射为 `button` + `task` |
| `numeric` | `numeric_display` | `tag` | 需要 Variable 依赖 |
| `lamp` | `indicator` | `tag` | 需要 Variable 依赖 |

`action` 只允许 `{"type":"switch_screen","target":"<screen-name>"}`。带 `action` 的按钮必须同时提供 `text_ref`，格式为 `String://...:ID[n]`；因为原生 `Button.text` 只接受 String 资源引用，内联字面文本会被实时 Schema 拒绝。视觉重建不能凭按钮外观推断导航目标；无源证据时不要写 `action`，把目标写入 `comment` 并列入 `unsupported`。

## 样式字段

- 颜色统一 `#RRGGBBAA`（alpha 在末两位）；写成 `#AARRGGBB` 会把深色底渲染成红色。
- 文字默认 `fill="#FFFFFF00"`、`border={"style":"noPen"}`；生成器 0.2.6+ 对 `TextInput` 自动输出 `picture:null`，去掉系统输入框浅色底图。
- `font_size` 为 5..255 整数；生成器输出 `"Npx"` 规范值。
- `rotation` 为整数；生成器输出 `"Ndeg"` 规范值。
- `alignment` 必须恰好包含 `horizontal`（left/center/right）与 `vertical`（top/center/bottom）。
- `font_bold` / `font_italic` / `font_underline` / `visible` / `pinned` 为布尔值；`TextInput` 不支持斜体/下划线。
- `comment` 为字符串。非 `source_backed` 且未写 `comment` 时，构建器自动加“视觉重建/合成标记”说明。

## 状态字段（EBPro 多状态）

`lamp` 元素可携带状态数组，迁移 EBPro S0/S1/S2 差异（详见 `native-screen-view.md` §3a）：

| 字段 | 约束 |
|---|---|
| `state_count` | 1..256 整数；声明后三个数组长度都必须等于它 |
| `fill_states` / `font_color_states` | `#RRGGBBAA` 颜色数组 |
| `text_states` | `String://...:ID[n]` 引用数组；ID 必须先存在于目标工程 |

- 生成器把全等数组折叠为标量输出（EBX 回读会把全等密集数组规范化为标量）。
- `text`（非状态）与 `text_states` 互斥：状态化 Lamp 的文字只能走 `text_states` 或省略。
- `TextInput`（`text` 类型）不接受状态数组；EBPro 多状态文字对文本类控件写入 `comment` 并列入 `unsupported`。

## 构建与校验

```bash
"$PY" "$SKILL/scripts/build_screen_from_spec.py" --spec "<spec.json>" --output-dir "<run>/screens" --force
"$PY" tools/validate_screen_json.py "<run>/screens/<name>.screen.json"
```

构建器默认拒绝覆盖已有文件；仅在明确复用输出目录时加 `--force`。构建通过后仍必须走原生 Schema、冲突、dry-run 与真实导入门禁，不能用本契约校验替代。
