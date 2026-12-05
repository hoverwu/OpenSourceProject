# 视觉重建路线（PDF / 截图基线）

## 何时使用

仅在源侧没有机器可读对象模型时使用：`.cmtp/.emtp` 无法解析出对象类型、几何、属性、事件与绑定；只有 PDF 导出、截图或 UI 可见文字。该路线生成的是**可编辑的近似画面**，不是原工程的语义迁移。

判定：`claim=visual_reconstruction`，manifest 必须 `acceptance_scope=partial`、`source_model_blocked=true`，`unsupported` 至少列出“源对象类型/几何/绑定/事件未恢复”。

## 允许的做法

1. 用 `scripts/source_inventory.py` 记录源工程与 PDF 哈希，必要时渲染指定页为基线 PNG。
2. 以基线 PNG 为唯一视觉依据，逐区域写 `screen-spec`：`rectangle` 作底板/面板，`text` 承载可见文字，`button`（无 `action`）承载按钮外观。
3. 颜色用 `#RRGGBBAA`；深色底配浅色字，浅色底配深色字。不要依赖默认字体颜色。
4. 文字统一用 `text_input` 内联字面文本；生成器输出 `picture:null` 去除 EBX 系统输入框底图。
5. 面板与文字分离：底板用 Rectangle，文字用 TextInput；避免把文字颜色写成与底图相近。
6. 逐画面独立 spec、独立中间 JSON、独立证据目录；画面名不得重复。

## 禁止的做法

- 不得把 PDF 近似坐标写成“从 `.cmtp` 恢复的坐标”。
- 不得因为看到按钮就创建真实 `switch_screen` 事件；没有源证据时写入 `comment` 并列入 `unsupported`。
- 不得把 `LW-xxx` / `SW_x` 等可见标签当成已建立 Variable 绑定。
- 不得把 `TextInput` 视觉按钮宣称成原 EBPro Button 对象。
- 不得把视觉重建工程升级为 full PASS。

## 验证重点

除通用严格门禁外，必须做一次**视觉回读**：

1. 保存并关闭工程；
2. 从磁盘重开，打开目标画面；
3. 截图并与基线 PNG 对比；
4. 确认文字可读、面板齐全、没有浅色输入框覆盖；
5. 运行 `scripts/verify_reopen.py` 确认对象数与属性零差异。

截图与双回读缺一不可：双回读证明对象写进去了，截图证明人眼能看清。

## 多状态迁移（EBPro S0/S1/S2 → EBX Lamp 状态数组）

EBPro「常用」页签可切换状态（S0/S1/S2/…），同一控件在不同状态下颜色/文字可能不同。迁移流程：

1. **逐状态取证**：在 EBPro 中依次切换状态并整页截图（隐藏叠加层等常量 UI）；用 connected-component diff 或像素 diff 量化每两个状态的页面级差异。
2. **停止规则**：若 S(n+1) 与 S(n) 页面级零差异，其后状态不再迁移（实测本项目 S3=S2，diff=0）。
3. **颜色差异** → `lamp` 元素的 `fill_states` / `font_color_states`（详见 `native-screen-view.md` §3a）。
4. **文字差异** → `lamp` 元素的 `text_states`，每项 `String://Project:ID[n]`；导入前先用 `scripts/setup_strings.py` 在目标工程建好字符串资源。
5. 纯文本类（`TextInput`）无法带状态数组：保留单一文本，逐状态文字写入 `comment` 并列入 `unsupported`。
6. 状态化候选仍走完整门禁：Schema → 冲突 → dry-run → 导入 → 双回读 → Save As → 关闭重开回读 → 截图。
7. 已知边界：EBX 无法按状态预览整页；逐状态正确性以回读 JSON 中 `text` / `fill` / `fontColor` 数组为准。

## 已知失败模式

| 现象 | 根因 | 修复 |
|---|---|---|
| 深色底变红 | 颜色写成 `#AARRGGBB` | 改 `#RRGGBBAA` |
| 文字不可见 | `Text.text` 不接受内联文字 | 改 `text_input` |
| 文字落在浅色块上 | TextInput 默认系统输入框底图 | 生成器输出 `picture:null` |
| 回读报 `fontSize` 不一致 | 整数被规范化为 `"Npx"` | 生成器输出 `"Npx"` |
| 离线 Schema 假通过 | 把 Socket 信封 `ok/result` 当 Schema | 解包 `result` 后校验 |
