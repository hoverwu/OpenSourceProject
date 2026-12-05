# EasyBuilder X（威纶通）MCP 控制方案

作者：hoverwu ｜ 版本：1.9.2 ｜ 建立：2026-11-06 ｜ 更新：2026-12-05 ｜ 依据：`RESEARCH-LEDGER.md` 与 `EASYBUILDERX-UIA-AGENT-GUIDE.md`（v0.5.2）

> 本文所有"已验证"条目均于 2026-11-06/07/24/25 在 EasyBuilder X V1.01.376s 上跑通；默认安装路径以 `%ProgramFiles%\EasyBuilderX` 表示。

## 1. 结论先行

EasyBuilder X **没有公开承诺的稳定编程接口**（无 COM/SDK/插件/工程 CLI；`ebxtool.exe` 仅审计 CSV 校验）。实测后，可行通路收敛为三条：

1. **L1 UIA 驱动（通用主力，已验证到端到端）**：普通权限 `uiautomation` + 专用 HTTP MCP 服务 `http://127.0.0.1:8788/mcp`（31 个注册工具 / 4 个常驻入口）；另有通用备用服务 8786（9 工具）。
2. **L1.5 本机 Screen View 预览（快速结构化路线）**：显式授权启用两个预览标记后，loopback Socket 支持画面 JSON 导入/导出与 Changeset；非公开稳定 API，仅本机版本已实测。
3. **L4 运行时验证（已验证到进程/端口/诊断器）**：离线模拟拉起 cMTRemote + com-x(8000) + dserver-x(24763) + 诊断器对象树。

**L2 工程文件层已判定关闭**：`.ebxprj` 是自定义二进制容器，payload 高熵（7.993 bit/byte、256 种字节全覆盖、strings 零命中、非 ZIP/tar/7z/gzip/xz/zstd），无法离线生成或打补丁。
**L3 结构化导入**：公开文档已证实字符串库 CSV/XLS/XLSX；本机技术预览另有 Screen View JSON，但未找到公开完整规范。`libxl.dll` 暗示报警/配方/表格可能有 Excel 通道，未逐个验证。

一个关键的不对称（决定方案形态）：**Ribbon 带完全不可 UIA 访问，而工作区面板完全可读**。所以驱动 = "Ribbon 走坐标地图 + 面板/对话框走 UIA 语义"。

## 2. MCP 落地形态（专用版已部署并自检通过）

主力：**EBX 专用 FastMCP 服务器**（七个领域、31 个注册工具、4 个常驻入口，`127.0.0.1:8788`，普通权限，v0.6.2）。

```
<项目根>\
  ebx_mcp_server.py        # 31 个注册工具；tools/list 仅 4 个入口
  start-ebx-mcp.bat        # 一键启动 8788（无需 UAC）
  ebx-mcp-smoke-test.py    # 自检：分层目录 + 检索 + 代理 + 直调兼容
  SKILL.md                 # Skill 源稿（与 MCP 同目录，便于整体打包）
  tools\sync_skill.py      # Skill + references 源稿 → %USERPROFILE%\.qoder-cn\skills 部署，并逐一校验 SHA-256
  tools\ebx_mcp_catalog.py # 分层目录、中文/英文检索、代理调用
  EASYBUILDERX-UIA-AGENT-GUIDE.md  # 知识手册（活文档）
  serve-http.py            # 备用：通用 uiautomation-mcp → 127.0.0.1:8786/mcp
  start-mcp-http.bat       # 通用版启动
  mcp-smoke-test.py        # 通用版自检（9 工具）
  tools\ebx_probe.py       # 六探针：wins/mods/tree/find/shot/status
  tools\ebx_act.py         # 驱动：shot/click_name/click_xy/keys/find/tree
  tools\sendinput.py       # SendInput 真实按键（Ctrl/Alt/功能键组合）
  tools\ebx_saveas.py      # 保存对话框：ValuePattern 写路径 + Invoke 保存
  out\                     # 全部 UTF-8 探测结果（截图/树/端口/状态）
  work\                    # 样例工程 Project.ebxprj / Project.ebxobj
```

专用工具（实测可用）：`ebx_status / ebx_launch / ebx_windows / ebx_tree / ebx_find / ebx_click_name / ebx_click_xy / ebx_ribbon / ebx_ribbon_map / ebx_screenshot / ebx_keys / ebx_save_as / ebx_open / ebx_new_project / ebx_compile / ebx_offline_simulate / ebx_stop_simulation / ebx_artifacts / ebx_screen_list / ebx_screen_open / ebx_screen_elements / ebx_uia_dump / ebx_import_screen_json / ebx_import_status / ebx_native_generate / ebx_native_import / ebx_native_patch_capture / ebx_native_patch_apply / ebx_native_clone_screen / ebx_native_query_objects / ebx_native_snapshot`。

**分层调用（v0.6.0）**：`tools/list` 只列出 `ebx_status / ebx_catalog / ebx_find_tools / ebx_call_tool`，其余 27 个工具隐藏但保留注册和旧名直调兼容。`ebx_catalog()` 返回七领域总览，`ebx_catalog(domain="native")` 返回紧凑摘要与参数名，`ebx_catalog(tool="...")` 才返回完整 Schema；`ebx_find_tools` 支持中文/英文/精确名检索，`ebx_call_tool` 走正常调用链执行。领域为 `project / observe / screen / native / uia / legacy_json / build`。这样避免把 31 份完整 Schema 全部塞入初始上下文；序列化字节实测 11,793 → 1,664 B（减少 85.9%，非 Token/账单口径）。

MCP 注册：`{ "url": "http://127.0.0.1:8788/mcp" }`（需用户同意 + 新开会话）。EBX 全系 asInvoker（Medium IL），**不需要提权壳**。
备用通用版：`{ "url": "http://127.0.0.1:8786/mcp" }`，9 工具，适合临时探查。

自检实测：v0.5.0 的 29 工具端到端通过；v0.6.0 增加离线生成/安全导入两个薄封装，共 31 个注册工具。隔离 HTTP `tools/list` 实测仅返回 4 个入口，目录、中文检索、代理调用和旧名只读直调通过。`ebx_status` 命中主窗；`ebx_find` 正常返回属性面板元素；`ebx_save_as / ebx_open / ebx_compile / ebx_offline_simulate / ebx_stop_simulation / ebx_screen_list / ebx_screen_open / ebx_import_screen_json` 全部端到端通过。补丁与复用核心均已完成真实工程回读验收；MCP native 薄封装共 9 项离线测试。

## 3. 控件地图（2026-11-06 实测）

### 3.1 坐标系（最容易翻车的点）

截图坐标 = **窗口内坐标**；屏幕坐标 = 截图坐标 + 窗口原点（主窗 rect 随窗口位置/分辨率变化，必须每次从 `BoundingRectangle` 读）。`ebx_act.py shot` 保存的就是窗口内画面。

### 3.2 Ribbon（仅坐标，UIA 不可见）

页签行 y=51（窗口内）：`文件(33) 常用(97) 工程文件(163) 元件(230) 资料/历史(298) IIoT(363) 检视(417) 工具(465)`；选中态额外出现 `一般属性(565) 事件(615)` 上下文页签。

工程文件页签（y=100）：编译(33) 在线模拟(98) 离线模拟(167) 下载PC>HMI(240) | 工程设置(328) 系统元件(392) 设备列表(455) 服务器列表(522) UAC(590) 语言(658) | 图片(727) 字符串(787) 数据类型(852) 变量(913) JS resource(972) 宏指令(1036) | 条件(1093)。

元件页签（y=100）：绘图组（线/曲线/折线/圆弧/圆/扇形/矩形/星形/条形/文字 A，x≈28-110）｜指示灯(143) 开关(193) 按钮(240) 项目选单(286) 滑动开关(338)｜数值(428) 文本(475)｜日期/时间(545) 持续时间(605)｜棒图(665) 嵌入窗口(720) 2D条码(775) PDF检视器(825)｜自定义(880)。

> 坐标会随 Ribbon 折叠状态/DPI 变化，使用前先用 `ebx_act.py shot` 复核。

### 3.3 工作区（UIA 可读，AutomationId 为空，按 Name 定位）

- 检视面板页签：`画面 / 窗口`；变量面板：`数值 / 算术`（表头 `名称 / 类型`）。
- 属性面板：`属性 / 事件 / 方法` 三页签；字段 `元件类型 / 名称 / 注释 / 只读 / 数值 / 数据格式 / 显示限制 / 显示当前值 / 模式 / 格式`；`最近的颜色`、`属性信息`。
- 画布：单个 `TabControl N=画面` + 深嵌套 `CustomControl`，**内容不暴露**（元件只能靠坐标放置/选中）。
- 状态栏：光标坐标 `(x, y)`、元件尺寸 `(w x h)`、缩放 `100%`、`CAP/NUM/SCRL`。
- 主窗口类名 `Qt5QWindowIcon`；标题 = `<工程名>.ebxprj - EasyBuilder X - V1.01.376s`（可据此判断保存状态与工程名）。

### 3.4 文件对话框（原生 Win32，AutomationId 齐全）

保存：`EditControl A=1001`（ValuePattern.SetValue 写全路径）→ `ButtonControl A=1`（保存）→ 成功产文件。
打开：文件类型 `A=1136`（仅 `*.ebxprj; *.ebxobj` 三类，**无 EBPro**）；文件名 `A=1148`。
对话框是独立 `#32770` HWND，且**不在主窗的 UIA 子树里**——必须 Win32 `EnumWindows` + `ControlFromHandle` 发现。

## 4. 已验证的端到端配方

### 4.1 启动与就绪判定

```
Start-Process "$env:ProgramFiles\EasyBuilderX\EasyBuilderX.exe"
等待 ≤8s：Get-Process EasyBuilderX | MainWindowTitle -like 'EasyBuilder X*' 且 Responding=True
```

### 4.2 新建工程（欢迎页）

UIA 读机型卡（`cMT3075XH` 默认）→ 坐标点"创建"（窗口内 1645,884）→ 主窗标题变为 `Project.ebxprj - ...`。系列下拉 `ComboBox N=... Down`、机型 `ListItemControl`（Name 为空，靠坐标/卡片文字识别）、方向 `CheckBox 水平/垂直`。

### 4.3 保存 / 另存为

文件页签 » 另存为 → `#32770` 窗口 → `EditControl 1001` SetValue 全路径 → `Button 1` Invoke → 校验文件存在与大小。**注意**：工程未改动时 Ctrl+S 无动作（新工程不脏）。

专用工具 `ebx_save_as(path)` 已把整条链路封装：自动点开文件后台（另存为 = 窗口内 42,253）、填路径、保存、覆盖确认（第二个 `#32770` 自动点"是"）、产物校验并记录 `last_project`。实测 31,751 B 保存成功，标题即时切换。文件后台坐标：新建 42,99 ｜ 打开 42,153 ｜ 保存 42,205 ｜ 另存为 42,253 ｜ 关闭 42,303 ｜ 反编译 42,355 ｜ 语言 42,408 ｜ 偏好设置 42,460 ｜ 关于 42,511 ｜ 退出 525,572。

### 4.4 放元件

元件页签 » 输入组按钮（窗口内 428,100 数值 / 475,100 文本）→ 画布单击（如窗口内 621,366）→ 生成元件（实测：数值 100x40 @ 工程坐标 475,137）；右侧属性面板立即联动，可直接改 `数值`（如 0 → 100）与 `数据格式`。元件出现在左侧"元件"列表（Name=数值）。

### 4.5 编译（含结果判定）

工程文件页签 » 编译（窗口内 33,100）→ 等待 → 检查：同目录 `.ebxobj` 更新时间前进；若失败会出现错误对话框（`#32770`）。

**关键修正（2026-11-06）**：编译是流式写大文件，中途会抓到半成品（实测 14,141,440 B），最终 79,368,013 B。判据必须是「大小与 mtime 连续两次采样稳定」，不能一看到变化就判成功。

**关键修正（2026-11-24）**：`编译中` 是非模态进度窗，不是错误。`ebx_compile` 现同时等待 `.ebxobj` 更新、大小/mtime 稳定、进度窗关闭，并识别明确失败标记。有效基线约 6.1 s；无绑定生成页约 7.1 s；不同次产物有几字节级差异，禁止用精确大小相等判断。

**目前仍无文本级编译日志读取**（记录面板折叠不展开，见 §8）。

### 4.6 离线模拟（运行时验证）

工程文件页签 » 离线模拟（窗口内 167,100）→ 三个进程 + 诊断器：
- `cMTRemote.exe`：显示端窗口 `cMT Remote ( Offline Simulation )`（类 `Qt5QWindowOwnDCIcon`）
- `com-x.exe`：TCP 8000；`dserver-x.exe`：TCP 24763（均非 HTTP，协议未逆）
- 「诊断器」窗口（类 `Qt5QWindowIcon`）：对象树 `Global Objects → Screen → 画面 → 数值` + Watch 变量监视
- 实测启动 4.6 s；三段进程级联启动，`cMTRemote` 出现后还要等 `com-x/dserver-x` 与窗口创建（约 2 s）再采样，否则回报缺项
- 收尾：`taskkill /F /IM cMTRemote.exe`（com-x/dserver-x 随之退出；`ebx_stop_simulation` 会复查残留）

> 首次会弹 Windows 防火墙授权——按用户规则不代为放行，由用户决定。

## 5. 方法论继承（来自 Sysmac Studio 实战）

1. 先 `SetProcessDpiAwareness(2)` 再做任何矩形/坐标操作。
2. 弹窗/对话框一律独立 HWND：搜索必须跨全部顶层窗口。
3. Git Bash 不能直传 `/xxx` 参数（MSYS 重写），走 .bat/.ps1 或 `//` 前缀。
4. 控制台禁打中文（cp936），全部 UTF-8 落盘再读。
5. 前台锁：`SetForegroundWindow` 失败时先按一次 Alt（`keybd_event`）再置前。
6. 截图按窗口矩形抓（`ImageGrab.grab(bbox=...)`），抓前必须确认 `GetForegroundWindow == hwnd`。
7. 点击前查 `IsEnabled/IsOffscreen`；Invoke 优先于坐标点。
8. MCP 返回的 `elementId` 在 `list_windows` 后失效，必须重新 `inspect_element_tree`。

## 6. EBX 专属坑（本次实测新增）

1. `uiautomation 2.0.29` 无 `IsVisible`；`IsOffscreen` 是**属性**不是方法（调用会 `'bool' object is not callable`）。
2. `EnumProcessModulesEx` 必须从 `psapi.dll` 取，且 `argtypes` 必须显式声明（否则 64 位指针截断 `OverflowError`）。
3. 截图坐标 ≠ 屏幕坐标（差窗口原点）；坐标地图随窗口位置/DPI/Ribbon 折叠变化。
4. `#32770` 对话框不在主窗 UIA 子树里 → `EnumWindows + ControlFromHandle`。
5. Ctrl+S 对新工程无效（不脏不存）；必须走"另存为"或先改内容。
6. 纯图标 Ribbon 按钮 `Name` 为空，只能坐标点击；且整个 Ribbon 对 UIA 不可见。
7. 编译产物 `.ebxobj` 79 MB 量级，注意磁盘与拷贝耗时。
8. 模拟器首次启动触发防火墙提示；不点"允许"不影响本机回环测试。

## 7. 方案编排建议

- **纯 UIA 路径**（推荐起步）：L1 完成"模板工程打开 → 页面/元件/属性操作 → 编译 → 模拟验证"，坐标为辅、UIA 为主。
- **批量文本/多语言**：走字符串库 CSV（L3，手册 8.2.3）。
- **工程骨架生成**：不可行（L2 关闭）。替代：把一个"母版工程"作为模板，用 UIA 复制画面/元件并改属性。
- **闭环反馈**：编译 = 产物时间戳 + 错误弹窗；运行 = 诊断器对象树/Watch（UIA 可读）；端口 8000/24763 待逆向后可升级为协议级回读。

## 8. 局限与未验证

- `com-x:8000` / `dserver-x:24763` 应用层协议未逆（裸 TCP 连接立即关闭、无数据）。
- 「记录」面板为折叠 Qt dock，双击标题不展开；编译记录文本读取未打通。
- 报警/配方/表格的 Excel（`libxl.dll`）导入导出入口未验证。
- 画布内容完全不暴露，元件选中/拖动只能坐标化；高 DPI 或 Ribbon 折叠时需重新采样坐标。
- 机型/系列/方向的非默认选择、画布拖动/多选/对齐、未保存工程的新建确认分支未验证。
- **公开稳定页面级 JSON API 未成立**：官方公开资料未找到完整 Screen View JSON / AI Socket 规范；打开对话框只认 `.ebxprj/.ebxobj`；已证实的官方结构化交换只有字符串表 CSV/XLS/XLSX、宏 `.ebm`、审计 CSV、图片。UIA 工作桥见 §11；本机技术预览见 §12。
- 原生导入现强制实时 Draft 2020-12 Schema 校验并在冲突时停止；`all_ok=true` 仍须结合操作级成功与引用完整性检查。
- 原生预览的内联文字与字符串库自动创建尚未解决；Project 变量需先在 EBX 创建，缺失变量占位会阻塞编译。设备 URI 原样回导失败，`tags[].address` 批量改写也不可用；改地址应修改变量库/设备标签或替换 JSON tag 后重新导入。
- JS Resource 仅证明文件可导入，未找到 JS Object/Action 执行入口；EBPro JS SDK 能力不能当作 EBX 实测。
- 本方案所有实测基于 cMT3075XH / 1024x600 / 中文界面的单机环境；原生预览仅验证 V1.01.376s。

## 9. 复现步骤

```bat
rem 1) 启动专用 MCP 服务（普通权限）
cd /d "<项目根>"
start-ebx-mcp.bat

rem 2) 自检（4 个常驻入口 / 31 个注册工具；若 NO_PROXY 含 [::1]，先清空）
set NO_PROXY=
set no_proxy=
python ebx-mcp-smoke-test.py 8788

rem 3) 启动 EBX 并探测
"%ProgramFiles%\EasyBuilderX\EasyBuilderX.exe"
python tools\ebx_probe.py status
python tools\ebx_act.py shot out\shot.png
```

## 10. 画面导航能力（2026-11-07 追加，已实测）

- **按钮 + 切换画面**是 EBX 唯一的跨页跳转方式：按钮 任务行「新增...」→ 切换画面 → 目标画面 → 确定。菜单与对话框坐标见 Guide §11.1；任务保存后显示「元件方法: 切换画面 "X"」。
- **按钮文字**在属性面板底部「标签」组，文本字段支持粘贴中文（Guide §11.2）。
- **启动页不可配置**：画面右键菜单、工程设置四页都没有「起始画面」；实测启动页恒为画面树中**最先创建**的那一页，树行也不能拖动换序（Guide §11.4）。要在主监控启动，只能在建工程时先建该画面（或在接受导航失效风险的前提下删页重建，并重配所有指向它的任务）。
- **批量生成导航键的正确顺序**：放元件 → 名称 → 任务 → 文本；每次放置前把属性面板滚回顶部，否则 `pane_kind()` 误判会留下重叠残件（Guide §11.3）。
- **模拟器截图**：被主窗遮挡后前台锁会让 TOPMOST/SetForegroundWindow 失效；重启模拟后 16 s 内操作，或 PostMessage 点击；页面坐标用近白包围盒换算（Guide §11.5）。
- 落地样例：管道加热工程 4 页 × 3 键右对齐导航条（Guide §11.6），离线模拟逐页点击通过。

## 11. 页面 JSON 迁移（2026-11-07 追加，已实测 40/40）

官方仍然没有页面级 JSON 通道，因此采用「自描述 JSON + UIA 重建」：

- **导出**：`tools/export_screen_json.py <画面>` → `out/<screen>.screen.json`，schema `ebx-screen/1.0`（`target` / `device` / `tags[]` / `used_tags[]` / `import` / `screen.elements[]`）。
- **导入**：`tools/ebx_screen_importer.py <json> [--screen 名] [--force] [--no-bind] [--no-nav] [--limit N]`；新建画面 → 拖拽标定画布原点 → 逐元件点 Ribbon 图标、画布拖框、写名称/文本/绑标签/建切换画面任务/写按钮文字。
- **实测**：`Alarm_Trend.screen.json` 重建整页 **40/40 元件、17/17 标签绑定、3/3 导航任务、3/3 按钮文字 ok**（≈29 min，截图核对布局一致），验证画面随后已删除，工程保持 4 页。
- **关键前提**：目标机同版本 EBX、主窗最大化 1920×1080(100%)、已有同名设备 PLC_NX502 与同名 CIP 标签；否则先导标签或 `--no-bind`。
- **交付包**：`out/Alarm_Trend.screen.json`、`out/ebx_screen_importer.py`、`out/IMPORT_README.md`、`out/EXPORT_IMPORT_RUNBOOK.md`。
- **边界**：样式取 EBX 默认值；报警条目、趋势图对象、动画、宏不在 schema 内；坐标为 1024×600 绝对像素。原生替代仍是同工程内画面全选复制粘贴。

### 11.1 MCP v0.2.0 通道（2026-11-07 追加）

页面级操作已固化进服务端（18 → 24 工具），不再需要直接跑脚本：

| 工具 | 用途 |
| --- | --- |
| `ebx_screen_list` | 画面树全部行 + `current_screen`（读属性「名称」，页签自绘不可读） |
| `ebx_screen_open` | 双击画面行 + 回读属性确认 |
| `ebx_screen_elements` | 当前画面元件列表（元件 dock 是左区第二棵 TreeControl） |
| `ebx_uia_dump` | 按 main/dialogs/popups/all 导出结构化 UIA 树（排查对话框宿主） |
| `ebx_import_screen_json` | 后台跑导入器，日志 `out/import_*.log`；参数 `screen/force/no_bind/no_nav/limit/no_save/wait` |
| `ebx_import_status` | 读日志尾部：`done/total/binds_ok/tasks_ok/finished/errors/tail` |

实测（2026-11-07）：4 行画面、`current_screen="主监控"`、`screen_open` `ok`、元件 7 行；导入 `limit=1,no_bind,no_nav,no_save` → `finished=true, done=1/40, errors=[]`，随后删除临时画面并保存，工程仍 4 页。修复点：`_prop_value` 遍历深度 16→30 才能读到 depth >18 的输入框。

## 12. 原生 Screen View JSON 与 AI 制图（2026-11-24 至 25 实测）

- **入口**：用户明确授权后创建 `technical_preview` 与 `enable_ebx_socket_server` 标记并重启 EBX；仅本机 V1.01.376s 验证，不宣称官方稳定支持。
- **客户端**：`tools/ebx_ai_socket.py` 从 `%APPDATA%/Weintek/EasyBuilder X/ai-sockets/<pid>.json` 发现 loopback 实例；NDJSON，Socket 协议 `"1.4"`，归档 Schema `"1.1"`。
- **转换/导入**：`tools/ebx_native_codegen.py` 把 `ebx-screen/1.0` 的 Text/Numeric/Lamp/Button 转为原生对象，支持变量引用与切屏任务，并执行冲突检查、导入、读回、导出、诊断。
- **实测**：8/8 控件导入，全流程约 0.5 s；无绑定页编译 7.1 s；离线模拟显示生成页，进入该页和点击生成按钮跳转“参数设定”均成功。
- **快速工作流**：先在 EBX `工程文件 > 变量` 创建 Project 变量，必要时经字符串表 CSV/XLSX 准备字符串 ID；再生成紧凑 JSON、导入并核验冲突/回读/未解析引用；最后编译与离线模拟。原生归档不能创建变量库或字符串库。
- **文字**：`displayString` 接受 `String://Project:ID[n]`、带 `path` 与 `indexReference` 或单个 `indexReferences` 的对象，或 `null`；普通内联文字被拒。已用既有字符串引用成功执行 `set_property`。
- **Changeset**：`{"schema_version":"1.4","method":"applyChangeset","params":{"operations":[{"type":"set_property","entity":"画面名/元件名","property":"text","value":"String://Project:ID[31]"}]}}`。
- **变量/地址**：真实 Project 变量 `rTempMeas` 经 `Variable://Project/rTempMeas` 绑定成功且无未解析引用。`all_ok=true` 只表示操作结构成功，转换器现在同时检查顶层/操作级 `success`、`unresolved_references` 与 `missing_references`。`tags[].address` 不改绑定；设备导出的 `Variable://[PLC]/GlobalVariables/<tag>` 原样回报 `index_references_are_missing`。
- **模板/复用**：原生支持 custom/composite model 的 Changeset 与导入导出方法，但跨工程模板复用保真度尚未验收。
- **JS**：Resource 文件可导入；未找到运行时/设计时执行入口，不能实现当前 AI 动态绘图目标。
- **证据**：`out/ai_socket/nobind_import/`、`out/ai_socket/offline_sim_c2.png`、`out/ai_socket/offline_sim_params_from_c2.png`、`out/ai_socket/project_variable_binding.json`、`out/ai_socket/device_exact_roundtrip.json`。
- **测试**：`python -m unittest discover -s tools -p "test_ebx_*.py"` 与验证器测试；当前完整离线回归共 61 项通过，覆盖预览协议、转换、未解析引用判定、增量补丁、补丁 MCP 封装、验证器与 MCP 模态框处理、原生复用、Socket 端口缓存和欢迎页打开兼容。

## 12.1 既有画面增量补丁（2026-11-25 实测）

**目的**：不重建整页，只修改既有控件或增加少量控件。`importScreenView` 对同名画面会创建副本，因此增量路线必须走 Changeset。

- **格式与工具**：`tools/ebx_native_patch.py`，schema `ebx-native-patch/1.0`；MCP v0.4.0 新增 `ebx_native_patch_capture(screen)` 与 `ebx_native_patch_apply(patch, dry_run=false)`；v0.5.0 增加复用工具后总计 29 个。
- **流程**：capture 画面快照与 canonical SHA-256 → 填写 operations / before → dry-run → apply → 导出回读 → 编译与模拟验收。
- **能力**：root 层 Text/Numeric/Lamp/Button；`set_property`、`set_event`、`add_entity` 与单独的 `remove_entity`。整数几何在补丁中用 JSON 整数，工具转换成原生要求的字符串；变量引用转换成 `{path}`；padding 使用四边整数对象。
- **并发与冲突**：基线哈希或 before 不匹配即停止；目标状态已满足时 no-op；新增对象同名但内容不同时报冲突，不覆盖。
- **失败语义**：Changeset 非原子，失败时可能已有前序操作生效。工具保存写前快照并尽可能逆序恢复属性/事件或删除本次新增对象；删除无法自动恢复，必须单独执行并以工程备份兜底。
- **真实验收**：新增 Text/Numeric/Button（字符串引用、Project 变量绑定、切屏事件）展开为 19 个原生操作，约 0.154 s；重复执行 no-op；三个临时对象分别删除后哈希恢复；既有 Numeric 六项几何恢复约 0.0497 s。
- **样例**：`examples/NATIVE_PATCH_RUNBOOK.md`、`examples/Native_Patch_Sample.json`；18 项补丁测试 + 4 项 MCP 封装测试通过。

### 12.2 官方批量能力边界（2026-11-25 核验）

- 字符串表可导入导出 CSV/XLS/XLSX，适合准备字符串 ID；表头、编码、重复 ID 等细节未记载，迁移前先做小样本 round-trip。
- 设备标签导入取决于驱动支持，不是通用变量 CSV 承诺。
- 智慧批次可套用共用属性/事件/方法；直接批量改地址未证实。
- 自定义模板只证实工程内复用与同步；未找到独立导出或跨工程部署格式。
- `ebxtool.exe` 公开文档仅提供版本与审计 CSV 校验，不是制图 CLI；EBPro JS SDK 能力不能套用到 EBX。

### 12.3 原生画面复用与快照验收（2026-11-25 实测）

**定位**：同一工程内快速复制已验证页面，不重新摆放控件。`tools/ebx_native_reuse.py` 与 MCP v0.5.0 的 `ebx_native_clone_screen` / `ebx_native_query_objects` / `ebx_native_snapshot` 已固化。

- **克隆**：导出源画面 → 深拷贝归档且只改画面名 → `detectImportConflicts` → 批量 `importScreenView` → 每个副本 `getViewByScreenName` → 比较仅排除 `name` 的 canonical SHA-256。一个归档可含多个改名副本，一次导入完成。
- **严格成功**：同时检查导入与操作级 success、未解析引用、缺失引用；`all_ok=true` 单独不够。
- **导航**：克隆完整保留源画面内部引用和切屏事件，不会把目标重定向为副本间导航；需要时再用 Changeset 补丁。
- **轻量查询**：`queryObjects` 只返回名称/类型/x/y，不能验证宽高、标签、事件或绑定。它用于快速抽检，不替代完整 capture/readback。
- **视觉证据**：`getSnapshot` 生成 PNG，工具复制到 `out/ai_socket/snapshots/` 并记录 SHA-256，避免后续覆盖；语义、视觉与编译结果联合验收。
- **失败边界**：导入不是事务，失败时可能已有部分副本落盘。工具保留证据并报失败，不自动删除；应由操作者打开 EBX 人工核对并清理。
- **实测**：两个 8 控件副本约 1.53 s，逐画面哈希均等于源 `d7eeef7f…`；PNG 哈希一致且首张视觉检查通过；删除后源哈希不变。全工程 133 对象轻量查询约 0.024 s。
- **客户端优化**：首次解析 Socket 实例后缓存端口；连接失败只清除自动解析端口，下一次调用重新发现，显式指定端口仍保持显式语义。

### 12.4 官方规范核查与导入安全门（2026-11-25）

- 核查威纶通官网产品页、操作手册列表、软件列表、教学与物件导向设计资料，**未找到公开的完整 Screen View JSON / AI Socket 规范**。官方对象/事件/模拟文档不能定义本工具的归档字段或 Socket 方法；EasyBuilder Pro AI 助理资料也不能作为 EBX 证据。
- 本机实时 `getScreenViewJsonSchema` 为 Draft 2020-12，`$id=https://weintek.local/schema/screen-view.schema.json`，接受归档 `"1.1"`/`"1.0"`；四个已保存原生归档全部通过。Socket 响应 envelope 的 `schema_version="1.4"` 与归档 `header.schemaVersion` 是两个字段。
- 修复实际缺陷：旧代码检测到同名画面冲突后仍可能导入并创建 `名称 (2)`；现在 `has_conflicts` 或 `conflict_count` 非零即返回 `IMPORT_CONFLICT`，不执行导入。
- 原生导入流程改为实时 Schema → Draft 2020-12 校验 → 冲突阻断 → dry-run 可选 → 严格成功/引用判定 → `getViewByScreenName` 与完整 `exportScreenView` 双重回读 → 诊断与证据落盘。缺 `jsonschema` 时 fail-closed。
- 新增 `ebx_native_generate` / `ebx_native_import` MCP 薄封装；生成离线执行，导入支持显式端口、证据目录与 dry-run。真实 dry-run 对既有画面正确返回冲突，未写 EBX。
- MCP v0.6.0 改为 4 个常驻入口 + 七领域分层目录，31 个工具保留旧名直调；中文别名检索使“增量补丁”优先命中 `ebx_native_patch_apply`。
- 完整离线回归 75 项 EBX + 4 项验证器通过；隔离 HTTP 确认仅列出 4 个入口，31 个工具均有领域标签。

## 13. 更新记录

| 日期 | 版本 | 内容 |
| --- | --- | --- |
| 2026-11-06 | 1.0.0 | 初版：L1 UIA + L4 运行时验证，坐标地图与 6 条配方 |
| 2026-11-06 | 1.1.0 | 专用 MCP 服务器 8788（18 工具）上线并实测；文件后台坐标；编译改稳定性判定（半成品 14 MB → 最终 79 MB）；模拟器级联等待与窗口类名；知识手册与 Skill 建立 |
| 2026-11-07 | 1.2.0 | 新增 §10 画面导航能力：按钮任务（切换画面）、按钮标签、启动页不可配置、批量生成顺序与 pane_kind 误判、模拟器截图前台锁与白底包围盒换算；管道加热工程 4 页 105 元件 + 12 导航键编译/模拟通过 |
| 2026-11-07 | 1.3.0 | 新增 §11 页面 JSON 迁移：`ebx-screen/1.0` schema、导入器实现与 40/40 实测；记录 HWND_TOPMOST 压窗、弹层需标题栏原生激活、任务菜单异步轮询、任务落盘需 ValuePattern 复核四个坑 |
| 2026-11-07 | 1.4.0 | MCP v0.2.0（24 工具）：§11.1 页面级通道 `screen_list/screen_open/screen_elements/uia_dump/import_screen_json/import_status`；修 `_prop_value` 深度；补 UIA 树模型、对话框三宿主、元件 dock 无 TabControl、文档页签自绘、NO_PROXY `[::1]` 与双进程说明 |
| 2026-11-24 | 1.5.0 | 新增 §12 原生 Screen View / AI Socket 技术预览；修正“编译中”误判与 `ebx_open` 模态框处理；记录 8 控件导入、编译与离线导航验收、文字/变量/地址/JS 边界及 12 项回归测试 |
| 2026-11-25 | 1.6.0 | 验证真实 Project 变量绑定、字符串 `displayString` 与 `set_property`；记录设备 URI 原样回导失败；导入判定增加未解析引用检查；20 项回归测试通过 |
| 2026-11-25 | 1.7.0 | 新增 §12.1 `ebx-native-patch/1.0` 增量补丁、capture/dry-run/apply、基线冲突、幂等、非原子回滚与真实性能；MCP 升 v0.4.0（26 工具）；增加 §12.2 官方批量边界；42 项离线测试通过 |
| 2026-11-25 | 1.8.0 | 新增 §12.3 原生画面复用：多副本一次导入、逐画面语义哈希、轻量查询与 PNG 快照；Socket 自动端口缓存；MCP v0.5.0（29 工具）；双副本哈希/快照实测通过、133 对象查询约 0.024 s；修复欢迎页 `ebx_open` 工具栏入口；61 项离线测试通过 |
| 2026-11-25 | 1.9.0 | 新增 §12.4 官方 JSON 规范核查与实时 Schema 安全门；修复冲突后仍导入的缺陷，增加 dry-run、严格引用判定和双重回读；新增原生生成/导入 MCP 封装；改为 4 个常驻入口 + 七领域分层目录（31 注册工具）；72+4 项离线测试通过 |
| 2026-11-25 | 1.9.1 | 修复 Skill 部署遗漏 `references/` 的缺陷；同步脚本同时部署 `SKILL.md` 与三份知识文档并逐一校验 SHA-256，支持开发/发布两种布局；新增 3 项同步回归，当前完整离线回归 75+4 = 79 项 |
| 2026-12-05 | 1.9.2 | MCP 0.6.2；新增 EBPro→EBX 通用转换 Skill 与 CMTP 中间格式校验；Lamp `text_states`；窄回归 104/104 + 19/19（4 项实时 Schema 测试在无本机快照时跳过） |
