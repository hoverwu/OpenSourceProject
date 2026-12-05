# EasyBuilder X 情报台账（已核实事实 + 来源）

作者：hoverwu ｜ 版本：0.9.19 ｜ 建立：2026-11-06 ｜ 更新：2026-12-05 ｜ 采集方式：官方站点直取 + 官方手册 PDF 解析 + 官方安装包实测元数据 + 本机 UIA / 原生 Socket 实测

本文件保留历史核实记录；后续更正以日期和证据范围为准。任何未实测的推断一律写在末尾并标注"未验证"。

## 0. 2026-11-26 更正与 CMTP 转换研究入口

- **可持续知识库**：`.cmtp → EasyBuilder X` 的结论按稳定编号 `CMTP-001` 起记录，包含证据级别、来源、边界、复现与下一步；详细知识条目按编号维护，本台账保留核实摘要。
- **当前结论**：未找到 EBX 直接导入 `.emtp/.cmtp` 的公开官方入口；主瓶颈是 EBPro 源侧完整设计语义提取，而不是目标 JSON 写入速度。
- **目标写入路线**：技术预览 Socket 是首选结构化通道；旧 UIA 导入器仅适合小规模回退。本地生成器/patch/validator 当前离线支持 Text/Numeric/Lamp/Button/Rectangle/Ellipse；Rectangle/Ellipse 共用形状映射，Ellipse 不支持 frameRadius。两类 Shape 仅完成离线 Schema、生成、patch 与回读比较，真实导入仍只对前四类有历史证据。
- **中间契约**：X4 已完成 `cmtp-intermediate/1.0` Schema、合成样例和语义校验器，9/9 测试通过；它是源/目标之间的中间格式，不是 `.ebxprj` 或真实源工程提取结果，详见 CMTP-026。
- **目标缺口**：X5 已汇总 EBX 写入能力矩阵；当前离线契约覆盖六类基础对象、单 Screen、根层与有限导航事件，其中 Rectangle/Ellipse 未做真实导入。依赖/Window/资源/宏/模板/复杂交互需专项，详见 CMTP-027。
- **验收设计**：X6 已定义 A0–A7、evidence manifest、失败分类与回滚；当前只有离线基线，端到端转换尚未执行，详见 CMTP-028。
- **2026-11-27 源侧实测**：X7 在工作副本中导出 1,429 行 Address CSV 与真实 `0_demo.ebm`；Label/String 表当前为空。源 `.cmtp` 与副本哈希未变。
- **2026-11-27 宏桥接**：真实 `.ebm` 已通过 EBX 官方导入、保存、编译、关闭/重开与二次导出；正文逐字节保持，但周期元数据由 `[true,20]` 变为 `[false]`，判定 PARTIAL，详见 CMTP-029。
- **2026-11-27 内部地址直接路径**：变量设备字段要求先新增设备；新增设备 19 类及 Weintek 两个子项均无 Local HMI/内部设备；数值字段 `123` 正对照成功、`LW-9000` 两次被清空；变量浏览器只有 `Project`。四条当前直接路径 BLOCKED/FAIL，详见 CMTP-030。最新 v6 地址模型仍为 1,429 条离线候选，未写入 EBX。
- **2026-11-27 原生日期/时间**：EBX 日期/时间“时钟时间”已在隔离工程创建、保存并关闭重开验证；系统组件 RTC DateTime/SetTime 目前只有手册证据，写回未实测。7 条 BCD 时间字段在 v6 中仅为原生语义部分候选，LW-9016 更正为只读。未创建 LW 绑定，未写时间寄存器，任意 LB/LW 间接访问仍未证实，详见 CMTP-031。
- **2026-11-27 源侧完整模型路线**：官方完整七类结构导出、对象剪贴板、可识别宿主 API 与只读内存均未形成可用模型；内存 packed 记录只能判 INCONCLUSIVE。PE 独立复核确认 `.docx` 导出属于 `SECS/GEM Config` 的 `Export Spec...`，邻近字符串为 `SECS GEM SPEC`、`MDLN`、`SOFTREV`、`SV/ECV/DVVAL:`、`Var List Dat`，因此排除为 HMI 对象模型路线；真实 `.docx` 未导出，详见 CMTP-032。
- **2026-11-29 `.EDE` 静态审计**：文件过滤器与邻近 BACnet/Tag/Address 字符串只支持较窄功能族假设。审计执行 PASS，但精确对话框归属与可访问导出范围均 INCONCLUSIVE；仅按 `EXCLUDED_AS_COMPLETE_DESIGN_OBJECT_EXPORT_ROUTE` 排除为完整 Screen/Window/Object 设计对象导出路线，不撤销 EBX JSON 目标能力结论。报告见 §18。
- **2026-11-27 Windows Tree UI 续验**：125% DPI 下 `(630,34)` 可进入“检视”，但多组复选框点击与拖拽均未显示左侧树；最终只出现右侧图片库，且异步渲染使开关归属不确定。证据 `work/cmtp-conversion/20261127-005300/logs/windows-tree-ui-probe.json`，判定 INCONCLUSIVE；不重复该 UI 路线。
- **2026-11-27 公开解析器检索**：中文与 GitHub/Gitee 定向关键词未找到可用 `.cmtp/.emtp` 解析器或 EBPro 宿主 SDK；第三方资料仅确认 `.ecmp/.ccmp` 的 EBPro 压缩归档语境，无容器规范或 EBX 读取证据。`TranslateMTPFileName` 与压缩扩展名继续只读静态审计。
- **2026-11-29 顶层模块审计**：113 个顶层 PE 中仅 `EasyBuilder Pro.exe` 含精确 `.cmtp/.emtp`；`dserver.exe` / `opcua.exe` 只有 5/2 个 `ProjectFile` 日志符号和 1 个 `Design::get_property`，无精确导出匹配，未建立 API 或加载器。`.mtp` 过滤器存在但无真实样例。审计执行 PASS，路线仍 INCONCLUSIVE，详见 §19。
- **2026-11-29 `.mtp` 样例调查**：本地两个声明根递归搜索为 0；官方 Demo Projects 未登录 HTML 有 126 个演示卡片/下载模态入口和 126 个 `.png`，项目包链接为 0；公开定向检索未取得 `.mtp`。调查执行 PASS，样例获取失败，格式仍 INCONCLUSIVE / SAMPLE_REQUIRED，详见 §20。
- **静态证据边界**：48 个 MTP 容器、目标 JPEG/zlib、4 个 `.flbx` PNG 等统计原为子任务报告；2026-11-26 20:49 已由独立窄范围脚本复跑并通过（48/48、43 个现代信封、214/214 PNG），详见 CMTP-006/007/010/025。验收只覆盖字节结构与计数，不证明对象语义或 EBX 兼容。
- **历史口径更正**：下文 §3 的“字符串 CSV 是唯一通道”、§4 的自动化入口清单、§5 的 `.ebxprj` 未验证、§6 的虚拟环境、§7/§8.1 的 EBPro 导入结论均需按本节和后续日期理解，不能脱离时间点引用。
- **回归基线**：当前安全窄回归为 116/116（EBX `test_ebx_*.py` 99 + Screen JSON validator 8 + CMTP intermediate validator 9）；任务 #14–#16 未复跑；#17 复跑 99/99；#20 复跑 109/109；#21 于 2026-11-29 复跑 116/116。2026-11-28 的 90/90（86+4）与 2026-11-26 的 75/75 + 4/4 = 79/79 均为历史基线，当时原生 59/59 是 EBX 套件子集，不重复累加。新增静态验收脚本的 6/6 合成单测通过；输出 `work/cmtp-research/static_evidence_acceptance_20261126.json`（PASS，SHA-256 `8827b5ab…`）。
- **安全边界**：所有 UI 实验只使用时间戳副本/新工程；源 `.cmtp` 与受保护 EBX 工程未修改，未连接真实 PLC、未上传/下载、未提交或推送 Git。
- **2026-12-02 接手 Qoder 暂停存档点**：修复并只读运行 Qoder 会话 `EasyBuilder工程转换调研` 留下的正文结构探针；坐标 = `38 + byte_offset`（parity 是扫描流标签），正文存在 48 B 精确重复段与 16 B 对齐重复 token，控制组全通过。结构线索成立，对象语义与完整转换仍 blocked；详见 CMTP-048 与 `work/cmtp-conversion/20261202-194520/`。
- **2026-12-02 记录边界续跑**：步长 48/16 的相等游程统计分别为 4,989/3,722 条 `>=48 B`（最长 8,608/8,640 B），起点集中在 `mod 48=0/16/32` 与 `mod 16=0`；随机/周期对照通过。支持对齐假设，但游程起点不是已证实记录头，对象语义仍 INCONCLUSIVE；详见 CMTP-049。
- **2026-12-02 EB Pro「检视」路线**：一次性副本上逐项切换显示项，证明 `元件 ID` 控制 `SW_x`、`元件地址` 控制 `LW-xxx`，可读到 6 个关联标签；未得到完整对象模型或机器可读属性，未生成/导入 EBX JSON，判定 PARTIAL/BLOCKED；详见 CMTP-050 与 `work/cmtp-conversion/20261202-201932/INSPECT-ROUTE-ASSESSMENT.md`。
- **2026-12-02 Screen View JSON 实测**：按用户要求用 6 个标签构造 synthetic 候选并在一次性 `.ebxprj` 真实导入；首次 changeset/preadback 大部分成功但 `rotation` 表示不一致，修复 `ebx_native_codegen.py` 0.2.2 后第二次 `IMPORT_OK` 且双回读 PASS；仍是管线验证，不是源侧重建；详见 CMTP-051 与 `EBX-IMPORT-VALIDATION-RESULT.md`。
- **2026-12-02 UI 模板部分转换**：以 EBPro 一次性副本确认画面 `示例画面`、6 个 ID/地址标签与 6 个导航文字，生成 12 marker 的 `.ebxprj` 并保存/重开回读；判定 PARTIAL / `source_model_blocked=true`，见 CMTP-052 与 `work/cmtp-conversion/20261202-2137-conversion/CONVERSION-RESULT.md`。

## 1. 产品与版本

| 项 | 值 | 来源 |
| --- | --- | --- |
| 软件名 | EasyBuilder X（威纶通/Weintek 新一代 HMI 图控编辑软件） | 官网产品页 `https://www.weinview.cn/EasyBuilderX` |
| 发布公告 | 2026-09-20（威纶通官网产品动态）/ 2026-09-15（Weintek 台湾新闻中心 Vol.68） | `https://www.weinview.cn/cpdt/3406.html`、`https://www.weintek.com/zh-TW/About/NewsDetail/ProductNews-Vol.68` |
| 最新版本 | **V1.01.376**，发布日期 2026-10-14 | 官网下载中心条目 `EasyBuilder-X-V1.01.376_20261014` |
| 官方直链 | `https://download.weinview.cn/Private/ProductFiles/Software/EBX/EBX-1.01.376-weinview.zip` | 下载中心 `https://www.weinview.cn/rj` |
| 下载校验 | CDN 有 **Referer ACL**：不带 `Referer: https://www.weinview.cn/` 直接 403（`X-Tengine-Error: denied by Referer ACL`） | 本机 curl 实测 |
| 包大小 | 284,311,195 B（与 CDN `Content-Length` 逐字节一致） | 本机实测 |
| zip SHA256 | `0b35da896b5fef864aefabbd28065f809c4c6788e69cfa538cd00dcefd7ebc1a` | 本机 certutil（官方未发布校验值，此值作为本机基线） |
| 包内容 | 单一 `setup.exe`（284,300,104 B，PE32 i386 GUI） | 本机解包 |
| setup.exe 元数据 | FileDescription/ProductName = `Weintek EasyBuilder X 1.01.376s`，FileVersion `1.01.376`，CompanyName `http://www.weintek.com` | `Get-Item .VersionInfo` |
| 打包器 | ~~WiX/Burn~~ **实为 Inno Setup**：安装目录含 `unins000.exe`，向导窗口类 `TWizardForm`（2026-11-06 安装实测修正） | 本机静态串特征 + 实际安装过程 |
| 官方手册 | 《EasyBuilder X 软件使用手冊》v1.01，188 页 PDF，`https://www.weinview.cn/storage/file/20260916/1789531034133350.pdf`（2026-11-26 按官方列表更正；历史误记为 `…3550.pdf`） | 官网 `https://www.weinview.cn/czsc` |
| 版本更新说明 | `EasyBuilder-X-1.01-ReleaseNotes-chs.pdf`（7 页） | 官网下载中心 |
| 与 EBPro 并存 | 官网软件导航同时列 EasyBuilder X / EasyBuilder Pro / Weincloud；**历史时间点**记录 EBPro V6.10.02.421（2026-08-27）。2026-11-26 复核：本机可执行文件 `6.10.02`、`Version.xml` 构建 `421 / 2026.08.26`、源工程内嵌 `6.10.02.421`；官方发布说明后续构建达到 `6.10.02.470`，不得把旧“最新”当作当前最新 | 下载中心 + 产品页导航 + 本机元数据 + 官方 Release Notes |
| 适用机型 | cMT X 系列（Weintek 新闻中心表述"支援 cMT X 系列"）；手册第 12.5 章为「HMI 机型」，可按系列切换 | 新闻中心 + 手册 |

## 2. 界面结构（来自官方手册 + 官网截图）

Ribbon 选项卡：**文件 / 常用 / 工程文件 / 元件 / 资料/历史 / IIoT / 检视 / 工具**。

- 元件分页功能区面板可见：绘图（线/曲线/折线/圆弧/圆/扇形/矩形/星形/条形/文字 A）、Switch/Button（指示灯、开关、按钮、项目选单、滑动开关）、Input（数值、文本）、Illustration（棒图、嵌入窗口、2D 条码、PDF 检视器）、自定义。
- 设计工作区面板：**元件**（当前项目所有组件，可加分层）、**自定义模板**（可加分组）、**变量**（数值变量 / 算术变量）、**属性**（所选物件的属性/事件/方法）、**记录**（设计记录 + 编译记录，上限 1000 笔，双击错误可跳转）。
- 属性直接编辑：侧边面板改参数，不弹对话框（对自动化友好）。
- 智慧批次修改：多选元件一次改共用属性/事件/方法。
- 缩放快捷键手册只给出一条明确可用：`Ctrl + 0` 回到 100%。

## 3. 数据/工程模型（手册要点，自动化生成时的语义层）

- 面向对象：每个元素是「物件」，由**属性 / 事件 / 方法**定义；支持**自定义模板**（自定义属性/方法/事件、实例概念、集中维护同步更新、可部署到外部环境复用）。
- 变量体系：**数值变量**（背景/全域层级，等同全局变量）与**算术变量**（作用域随算式引用对象动态收敛）。作用域三层由宽到窄：**背景 → 前端(Viewer，含 HMI 本地屏与 cMT Remote) → 特定画面**。规则：引用者不得依赖存活时间比自己短的源；跨画面一律经背景数值变量中转；违反则**编译期报错**。
- 数据类型：IEC 风格（BOOL/USINT/UINT/UDINT/ULINT/STRING/DateTime/IPv4…），手册明确 BYTE/WORD/DWORD/LWORD 可按位存取；支持结构体成员逐个绑定、Bool 属性用条件表达式绑定。
- 命名空间（5.1）+ 数据类型库（5.2）+ 变量库（5.3）+ 设备列表（4.1，含设备属性/事件/方法）+ 服务器列表（4.2）。
- 字符串库支持 `.csv` 导入/导出（8.2.3）。**历史口径**：在 2026-11-06 的调查范围内它是唯一已证实的结构化批量通道；2026-11-26 已补充技术预览 Socket 的 Screen View 结构化导入/导出、String Table 多格式交换与 Label/Address Tag 交换，不能再概括为“唯一通道”。
- 宏指令（16 章）：`macro_command main() ... end macro_command`，读写变量走 URI 式路径：
  `GetVariable(value, "Variable://Namespace/Variable")` / `SetVariable(...)`；有子函数、内置函数列表、用户自定义函数库（工程内 `*.ebxprj` 级 vs 外部环境 External 级两种来源）。
- 其它子系统：条件（9）、UAC 用户权限（10）、资料取样/趋势图/资料显示（11）、工程文件设置（12：一般/远端/安全/HMI 机型）、报警（13）、配方（14）、Weincloud + EasyAccess 2.0 + 仪表板（15）、图片库（17）、cMT Remote（18）、**Modbus TCP/IP 服务器（19，HMI 侧把变量映射成 Modbus 寄存器，含地址浏览器视图）**、审计追踪（20）、系统元件（21：一般属性/网络/背光灯）、变量作用域（22）。

## 4. 官方命令行面（关键负面结论）

- 手册 20.5 节：`ebxtool.exe` **只做审计追踪 CSV 完整性校验**，命令面仅 `--version` 与 `audit verify "<file.csv>"`；退出码 0=完整 / 1=被改 / 2=路径或格式或输入不对 / 3=工具内部错误。手册要求从 PowerShell 或 CMD 运行，明确"不支持鼠标双击执行"。
- **没有**任何编译、下载、新建工程、批量改属性的 CLI；**没有** COM/OLE 自动化接口、**没有** SDK/插件/二次开发接口的记载（手册全文 `脚本`/`API`/`插件`/`二次开发` 命中数为 0）。
- **2026-11-06 历史结论**：当时确认的入口为 ①UIA 界面驱动 ②工程文件本体（`.ebxprj`）③字符串表 CSV 导入 ④运行时侧。**2026-11-26 更正**：技术预览 Socket 已提供 Screen View 结构化导入/导出、changeset、clone/query/snapshot；这是本机技术预览通道，不是公开稳定 API，也不改变 `.ebxprj` 不可直接合成/打补丁的边界。

## 5. 工程文件格式

- 可编辑工程 = **`.ebxprj`**；编译产物 = **`.ebxobj`**；`文件 » 反编译` 可把 `.ebxobj` 还原成可编辑 `.ebxprj` 并在 EBX 中打开。
- 官网"为什么选择 EBX"明确：**支持以旧版 EasyBuilder X 开启新版项目文件**（版本前向兼容策略）。
- `.ebxprj` 内部是单文件、ZIP 还是目录：**历史未验证项**；后续安装实测已在 §8.1 第 3 项回填为单文件自定义二进制容器，见 CMTP-015/020 的写入边界。

## 6. 本机接入条件（实测）

- Windows-MCP（`windows_mcp` v0.8.8，uv tool 装在 `%USERPROFILE%\AppData\Roaming\uv\tools\windows-mcp`，HTTP `http://localhost:18000/mcp`，手动启动 `%USERPROFILE%\.windows-mcp\start-server.cmd`）：**本会话端口 18000 未监听**，且本会话 MCP 目录快照里没有 Windows-MCP ⇒ 本会话调不到，需新会话或走 PowerShell/Python UIA 通路。
- 可复用资产：**2026-11-26 更正**：本项目本地 `.venv` 不存在；当前测试使用 `<venv>\Scripts\python.exe`（Python 3.13.15，`uiautomation 2.0.29` / `fastmcp 3.4.6` / `jsonschema 4.26.0` / Pillow 12.2.0）。系统 Python 缺这些依赖，未安装或修改依赖文件。
- 方法论资产：另一个 Omron Sysmac Studio UIA 项目沉淀的同类手册（UIPI/IL、DPI、弹窗独立 HWND、cp936、MSYS 斜杠参数等 12 类坑全部实测过，不在本仓库）。
- 官方站点/CDN 域名：`www.weinview.cn`、`download.weinview.cn`（下载用途，无凭据、无本机数据外发）。

## 7. 未验证清单（必须实测后才能进方案正文）

1. EBX 的 UI 技术栈（Qt / .NET WPF / Win32+MFC / Electron / WebView2）→ 决定 UIA 树质量与坐标策略。
2. EBX 进程的完整性级别：是否需要管理员运行 → 决定 Medium-IL 的 MCP 能否看到它的 UIA 树（Sysmac 就是因为 High IL 才卡住）。
3. `.ebxprj` 的真实形态与可解析性（ZIP? 目录? 二进制?）→ 决定"文件级生成"这条路能不能走。
4. 离线模拟器是独立进程还是内嵌、监听哪些端口 → 决定运行时验证通路。
5. Ribbon/侧边面板的 UIA 暴露粒度（有没有 AutomationId、画布是否只暴露成一个 Pane）。
6. 是否支持导入 EBPro（`.emtp`/`.cmtp`）工程——手册与公开产品资料未见记载；2026-11-26 官方手册/发布说明检索仍未找到公开入口或文件过滤器。**隐藏/未公开路线未验证，不能把“未找到公开入口”写成“绝对不支持”**，详见 CMTP-004。
7. `ebxtool.exe` 在安装目录的实际位置与是否还有未写进手册的子命令（跑 `--help` 看）。

## 8. 实测回填（2026-11-06，安装后全部验证）

安装落点：`%ProgramFiles%\EasyBuilderX`（注意无空格）；版本 `V1.01.376s` / build `2026.10.14`（`Version.xml`）；edition `WEINVIEW`（`edition`，UTF-16LE）。安装器实为 **Inno Setup**（`unins000.exe` + `TWizardForm`），不是 WiX/Burn。

### 8.1 第 7 节七项未决事实的结论

| # | 问题 | 实测结论 |
| --- | --- | --- |
| 1 | UI 技术栈 | **Qt5 + QtitanRibbon/QtitanDocking**。目录内 `Qt5Core/Gui/Widgets/Quick/Qml.dll` + `QtitanRibbon5.dll` + `QtitanDocking3.dll`；主窗 UIA 类名 `Qt5QWindowIcon` |
| 2 | 进程完整性级别 | 全部 **asInvoker（Medium IL）**：`EasyBuilderX.exe` / `com-x.exe` / `dserver-x.exe` / `cMTInspector.exe` 的 manifest 均为 asInvoker ⇒ 普通权限 UIA 可直接操作，无需提权服务 |
| 3 | `.ebxprj` 真实形态 | **单文件自定义二进制容器，payload 加密/高熵**：魔数 `18 52 74 00`，随后 `03 00 02 00 00 00 78 01`；全文件熵 7.993 bit/byte、256 种字节全覆盖、`strings` 零命中；非 ZIP/tar/7z/gzip/xz/zstd。⇒ **不可离线生成或直接打补丁**（L2 文件级方案关闭） |
| 4 | 离线模拟器形态 | 由「工程文件 » 离线模拟」拉起三进程：**cMTRemote.exe**（显示端，窗名 `cMT Remote ( Offline Simulation )`）+ **com-x.exe**（监听 `0.0.0.0:8000`）+ **dserver-x.exe**（监听 `0.0.0.0:24763`）；另开「**诊断器**」（cMTInspector 窗口）实时显示对象树 `Global Objects → Screen → 画面 → 数值` 与 Watch 变量表。两端口不响应 HTTP（裸 TCP 连接无数据，协议未逆） |
| 5 | Ribbon/侧栏 UIA 暴露粒度 | **两极分化**：Ribbon 带（Qtitan 自绘）只暴露 139px 的 `MenuBarControl` + 唯一项 "Minimize the Ribbon"，**8 个页签与按钮全部不可见**；而工作区面板（检视/属性/变量/记录页签、属性字段、状态栏、画布 Tab）Name+矩形完整可读，AutomationId 全为空。文件对话框是原生 Win32（`#32770`/Shell），AutomationId 齐全（文件名 `1001`、保存 `1`、取消 `2`、文件类型 `1136`） |
| 6 | EBPro 工程导入 | **2026-11-06 本机对话框实测**：打开对话框文件类型仅三项：`工程文件 (*.ebxprj; *.ebxobj)` / `Binary Project (*.ebxprj)` / `Object Project (*.ebxobj)`。这证明当时公开 UI 未见 `.emtp/.cmtp` 入口，**不能证明所有隐藏/内部/未来版本绝对不支持**；2026-11-26 官方资料复核仍无公开迁移说明，详见 CMTP-004。 |
| 7 | ebxtool 实际子命令 | `1.0.0`，`--version` 返回 `1.0.0`；`--help` 只有 `audit -- verify the check code of an Audit Trail backup CSV`；裸执行打印用法并退出码 2。**无隐藏子命令**（与手册一致） |

### 8.2 新增事实（安装后实测）

- 主程序 `EasyBuilderX.exe` 44.7 MB；辅助 exe：`cMTInspector.exe` 63 MB（诊断器）、`cMTRemote.exe` 89 MB、`com-x.exe` 10 MB、`dserver-x.exe` 17.7 MB、`DisplaySetting.exe`。
- 自带 `libxl.dll`（Excel 读写引擎）⇒ 报警/配方/表格类可能存在 Excel 导入导出（未逐个验证）；`ebpro-project`（29 KB 文本）、`device-type.json`（12 KB 机型库，机器可读）、`Config.xml`（18 KB）。
- 用户配置：`%APPDATA%\Weintek\EasyBuilder X\{config.ini,ui-state.ini,Macro\}`；config.ini 仅语言项，未存工程路径。
- 新建工程默认机型 cMT3075XH / 水平 / 1024x600；保存对话框默认目录为安装目录（`driver/firmware/...` 可见）。
- 编译产出 `.ebxobj` 与被选中工程**同名同目录**（本次 79.4 MB，含全部固件与资源）；编译同时 `.ebxprj` 自动回写（25,416 → 31,751 B）。
- `uiautomation 2.0.29` 在本机的三个 API 坑（实测）：① 没有 `IsVisible` 属性；② `IsOffscreen` 是**属性**不是方法；③ `EnumProcessModulesEx` 需从 `psapi.dll` 取且必须给 `argtypes`（否则 64 位指针截断报 OverflowError）。
- MCP 服务：`uiautomation-mcp` 经 `serve-http.py` 跑成 `http://127.0.0.1:8786/mcp`（普通权限即可），自检 9 工具全通，`list_windows` 可见 EBX，`inspect_element_tree` 前 6 层 93 节点。

### 8.3 端到端已跑通的控制原语（普通权限 UIA，全部实测）

1. 启动：`Start-Process EasyBuilderX.exe` → 8 秒内主窗就绪（PID <pid>，Responding=True）。
2. 欢迎页：UIA 读机型卡片/系列下拉/"创建"按钮；坐标点在"创建"（screen 偏移 = 截图坐标 + 当次窗口原点）→ 工程创建成功。
3. 保存：文件页签 » 另存为 → 原生对话框 `EditControl A=1001` 用 ValuePattern 写全路径 → `ButtonControl A=1` Invoke → `.ebxprj` 落盘。
4. 放元件：元件页签 » 输入组按钮（坐标）→ 画布单击（坐标）→ 数值元件生成（100x40 @ 475,137），属性面板立即联动（元件类型/名称/数值/数据格式 LREAL 等全部可读）。
5. 编译：工程文件页签 » 编译（坐标）→ 无错误弹窗，`.ebxobj` 与 `.ebxprj` 同步落盘。
6. 运行验证：工程文件页签 » 离线模拟 → cMTRemote + com-x(8000) + dserver-x(24763) 三进程 + 诊断器对象树。

### 8.4 仍未验证（不进方案正文，作为下一轮）

- `com-x:8000` 与 `dserver-x:24763` 的应用层协议（非 HTTP，需逆向或抓包）。
- 「记录」面板（Qt dock 折叠条双击不展开）内编译记录的可读性；目前用「文件产物时间戳 + 有无错误弹窗」间接判断编译结果。
- 报警/配方/表格的 Excel（libxl）导入导出入口。
- `device-type.json` / `ebpro-project` 的完整语义。

## 9. 专用 MCP 与知识固化（2026-11-06 追加，全部实测）

### 9.1 专用服务器

- `ebx_mcp_server.py`（FastMCP HTTP，`127.0.0.1:8788`，普通权限），`start-ebx-mcp.bat` 启动，`ebx-mcp-smoke-test.py` 自检；当前 31 个注册工具、4 个常驻入口（v0.6.2；v0.5.0 时为 29 个平铺工具）。
- 工具清单：status / launch / windows / tree / find / click_name / click_xy / ribbon / ribbon_map / screenshot / keys / save_as / open / new_project / compile / offline_simulate / stop_simulation / artifacts / screen_list / screen_open / screen_elements / uia_dump / import_screen_json / import_status / native_generate / native_import / native_patch_capture / native_patch_apply / native_clone_screen / native_query_objects / native_snapshot；目录/检索/代理由 `ebx_catalog / ebx_find_tools / ebx_call_tool` 提供，不计入领域工具数。
- 与通用 `uiautomation-mcp`（8786，9 工具）并存，专用版把坐标地图与对话框 ID 固化，减少每次探索。

### 9.2 工具实测结果

| 工具 | 结果 |
| --- | --- |
| `ebx_status` | 命中主窗 PID <pid>；窗口矩形 `<x>,<y> <w>x<h>`（本轮与上一轮 `<x>,<y>` 不同 ⇒ 原点会漂移，必须现读） |
| `ebx_save_as` | `ValuePattern` 写路径 + `Button A=1`；`.ebxprj` 31,751 B 落盘；标题即时切换；记录 `last_project` |
| `ebx_open` | 文件后台 » 打开 » 原生对话框；标题按 basename 等待切换，实测通过 |
| `ebx_compile` | 约 5.7 s；中途抓到半成品 14,141,440 B，最终 79,368,0xx B（观测到 …008/013/016）⇒ 必须等大小/mtime 连续稳定；产物有几字节级差异，禁止精确大小判等 |
| `ebx_offline_simulate` | 4.6 s 拉起 cMTRemote / com-x(8000) / dserver-x(24763)；模拟器窗口 `cMT Remote ( Offline Simulation )` 类 `Qt5QWindowOwnDCIcon`，另有中文名窗口 类 `Qt5QWindowIcon`（诊断器）；`include_related` 可列模拟器窗口 |
| `ebx_stop_simulation` | `taskkill cMTRemote` 后 `leftovers=[]` |

### 9.3 文件后台坐标（窗口内）

新建 42,99 ｜ 打开 42,153 ｜ 保存 42,205 ｜ 另存为 42,253 ｜ 关闭 42,303 ｜ 反编译 42,355 ｜ 语言 42,408 ｜ 偏好设置 42,460 ｜ 关于 42,511 ｜ 退出 525,572。

### 9.4 新坑

- Git Bash 终端按 cp936 解码，MCP 返回的中文 JSON 在终端显示为乱码；数据本身是正确 Unicode（看文件/Python 对象，别以终端显示判断）。
- 文件后台打开时点 Ribbon 页签会点在遮罩上 ⇒ 先 `Esc` 关后台（专用工具已内置）。
- 模拟器三段进程级联启动，`cMTRemote` 出现后需再等约 2 s 才有 `com-x/dserver-x` 与窗口。

### 9.5 页面 JSON 导入/导出（2026-11-06 核实）

- **公开页面级 JSON 规范未找到**：文件菜单仅新建/打开/保存/另存为/关闭/反编译/语言/偏好设置/关于；打开对话框仅 `*.ebxprj`/`*.ebxobj`；反编译只做 `.ebxobj → .ebxprj`。2026-11-25 官方资料复核未找到完整 Screen View JSON / AI Socket 规范，见 §14。
- 官方全部导入导出：字符串表 `.csv/.xls/.xlsx`（运行时 `.txt`）、宏指令 `.ebm`、审计 CSV、图片。手册中 JSON 仅出现在授权/证书/设备错误码，与画面无关。
- 替代路径：JSON→EBX 用 UIA 驱动（已验证放元件/改属性原语）；EBX→JSON 用检视面板枚举画面 + 元件面板枚举元件 + 属性面板/状态栏回读（适合清单/审计，不是备份）；自定义模板仍是加密工程内对象，不能导出 JSON。

### 9.6 固化产物

- 知识手册：`EASYBUILDERX-UIA-AGENT-GUIDE.md`（当前 v0.5.1，活文档，含更新记录与更新协议）。
- 方案：`EBX-MCP-CONTROL-PLAN.md`（当前 v1.9.2，含 §11.1 UIA 页面通道、§12.1 原生增量补丁、§12.3 原生复用与 §12.4 规范/安全门）。
- Skill：源稿 `SKILL.md`（与 MCP 同目录，作者 hoverwu，当前 v0.9.0，31 注册工具 / 4 常驻入口 + UIA 树模型 + 补丁/复用配方 + EBPro→EBX 转换入口）；部署副本为 `%USERPROFILE%\.qoder-cn\skills\easybuilder-x-mcp\`，用 `tools\sync_skill.py` 同步 `SKILL.md` 与 `references/` 三份手册，`--check` 对四份文件逐一校验 SHA-256。
- 更新协议：新知识 → 手册对应小节 + 更新记录 → 必要时加 MCP 工具并自检 → 同步 Skill / 方案 / 本台账；未实测只进"未验证边界"。

## 10. 按钮导航 / 切换画面 / 启动页（2026-11-07 实测）

| 事实 | 证据 |
| --- | --- |
| 按钮「任务」行「新增...」(1355,433) 弹出任务菜单，含 设置数值/呼叫元件方法/切换画面/弹出窗口/关闭弹出窗口/键盘输入/导入导出字符串表/新增 if/while/等待/延迟 | out/taskdlg2.png |
| 「切换画面」菜单项 (1434,504) → 358×267 对话框（781,392）：类型、画面下拉(885,479..1117,505)、动画、确定(1022,608)/取消 | out/switch_menu.png、switch_combo.png |
| 画面下拉列表为 Qt5QWindowPopupDropShadowSaveBits，条目不可 UIA 枚举；按 popup 行高几何点选 | out/switch_combo.png、switch_picked.png |
| 配置成功后任务行显示「元件方法: 切换画面 "参数设定"」 | out/switch_done.png |
| 按钮「标签」组（面板底部）：文本/字体/字体尺寸(16)/粗体/斜体/下划线/颜色/对齐；文本 ComboBox 可粘贴中文 | out/props_bottom.png、nav_主监控.png |
| 属性面板停在底部时 pane_kind() 读不到元件类型 → 成功的放置被误判 place_failed，留下重叠未命名按钮 | nav_build 日志 + 元件列表截图 |
| 元件列表行可作为重叠元件的选择入口，选中后 Delete 可删 | nav_clean/nav_fix3 日志 |
| 画面属性行：名称 345 / 注释 379 / 底层 413；画面右键菜单无「设为起始画面」；工程设置四页也无该选项 | out/projset.png、probe_screen_events.png、start_menu.png |
| 启动页 = 画面树最先创建的画面（报警与趋势），树行拖动不换序 | sim_start.png、sim_tour_boot.png、reorder.png |
| 删除被导航任务引用的画面弹「所选窗口正被其他功能使用…是否仍要删除」；重建会换内部 ID，导航任务可能失效 → 先备份 .ebxprj | out/screen_del1.png |
| 模拟器被 EBX 遮挡后 SetForegroundWindow/TOPMOST 均可能失效，截图拍到 EBX；可靠做法是重启模拟并在 16s 内操作 | sim_page_param.png、list_sim.py 输出 |
| 模拟器客户区含渐变边框，页面等比缩放居中；用近白包围盒换算 canvas→客户区 | sim_pw.py 输出 page box、sim_tour_*.png |

### 10.1 本次交付（管道加热 HMI）

- 示例 HMI 工程：4 页 / 105 元件 / 12 个导航键；`.ebxobj` 81,500,378 B（2026-11-07 17:28）。工程文件与运行产物不随发布包分发。
- 画面：主监控 29 / 参数设定 18 / 手动维护 21 / 报警与趋势 37 元件，全部绑定 PLC 全局变量；每页右下 3 个导航键（共 12 个）。
- 模拟验证：启动页 报警与趋势 → 主监控 → 参数设定 → 手动维护 → 报警与趋势 逐页点击通过（out/sim_tour_*.png）。

## 11. 页面 JSON 迁移实测（2026-11-07）

| 事实 | 证据 |
| --- | --- |
| `ebx-screen/1.0` 导出：`out/Alarm_Trend.screen.json`（20,274 B，UTF-8 无 BOM），40 元件 / 38 标签清单 / 17 实际使用 / `import.native_json_support=false` | 文件本身；`tools/export_screen_json.py` |
| 导入器从 JSON 重建整页：40/40 元件成功（20 文本 / 9 灯 / 8 数值 / 3 按钮） | 作业日志 elev_out.txt「[ok] 已重建 40 个元件到画面 报警与趋势_导入验证」 |
| 标签绑定 17/17 ok（doAlarm、xTripLatched、xOverTemp、diOverTemp、xFlowBad、xPermit、rTempMeas、rTempIn、rFlow、rPowerCmd、ai*Raw、diHeaterReady、diFlowOk、doHeaterEnable） | 日志逐条「[bind] … : ok」 |
| 3 个导航任务 ok（主监控/参数设定/手动维护）且经重开对话框复核；3 个按钮文字 ok | 日志「[task] … : ok」「[label] … : ok」；out/now3.png |
| 重建画面布局与原页一致；验证后删除该画面并保存，工程仍为 4 页 | out/now3.png；del_screen.py 输出 after 列表 |
| 主窗 HWND_TOPMOST 会让后续对话框/弹层/右键菜单生成在其下方（UIA 可见、屏幕不可见、点击落空） | out/fore.png、probe_topmost 日志 |
| 切换画面下拉必须先点对话框标题栏激活，弹层才渲染；否则点击/键盘/SelectionItemPattern 全无效 | out/tm1.png、probe_switchdlg* 日志 |
| 「新增...」任务菜单异步绘制，需 1.5 s 轮询；任务行自绘不可读，落盘须重开对话框读「画面」ValuePattern | task_once 日志、out/task_once.png |
| 完整重建耗时 ≈29 min（40 元件，每件 30~60 s） | 19:49→20:18 作业日志 |

### 11.1 交付包

- `out/Alarm_Trend.screen.json`（数据）、`out/ebx_screen_importer.py`（便携导入器）、`out/IMPORT_README.md`（前提/步骤/排错）、`out/EXPORT_IMPORT_RUNBOOK.md`（导出与导入全过程）。
- 源工具：`tools/export_screen_json.py`、`tools/ebx_screen_importer.py`、`tools/del_screen.py`、`tools/open_target.py`、`tools/mcp_call_once.py`。

## 12. MCP v0.2.0 / UIA 树模型实测（2026-11-07）

| 事实 | 证据 |
| --- | --- |
| 服务端 24 工具全部注册 | `ebx-mcp-smoke-test.py` 输出 `tools(24): ...` |
| 画面树 = 左区第一棵 `TreeControl`，4 行（报警与趋势 240 / 主监控 268 / 参数设定 296 / 手动维护 324，x=26 w=222 h=28） | `ebx_screen_list` 返回 |
| 当前画面只能读属性面板「名称」；文档页签是自绘，`TabItemControl` 恒空 | `current_screen="主监控"`；out/dump_left.py 输出无 TabItem |
| 元件 dock **没有 TabControl**，是左区第二棵 `TreeControl`（x=26 y=420 w=208 h=28） | `ebx_screen_elements` 返回 7 行 |
| 属性面板嵌套 depth >18，16 层遍历读不到值；`_prop_value` 改 30 层 + 控件引用取值后恢复 | 修复前后 `ebx_screen_open` 由 `ok=false` 变为 `{"ok":true,"opened":"主监控","attempt":0}` |
| 对话框三种宿主：子 `WindowControl` / 顶层 `#32770` / 无标题顶层 `Qt5QWindowIcon`；要跳过 1×1 `Qt5QWindowToolSaveBits*` | `_find_dialog` / `_find_visible_dialog` 实现；out/mcp_state4.png |
| `ebx_import_screen_json` 后台通道可用：`limit=1,no_bind,no_nav,no_save` → `finished=true, done=1/40, errors=[]` | out/import_20261107_204815.log |
| 试跑临时画面删除后工程仍 4 页，保存成功 | del_screen 输出 `[after] ['报警与趋势','主监控','参数设定','手动维护']` |
| 本机 `NO_PROXY` 含 `[::1]` → httpx `InvalidURL: Invalid port: ':1]'`，客户端须先清空 | 实测报错与修复后 `CLIENT OK` |
| venv `python.exe` 启动服务出现父子两个同名进程，属正常 | `Get-CimInstance Win32_Process` 显示 ParentProcessId 指向同名进程 |

## 13. 原生 Screen View / AI Socket 与代码生成（2026-11-24）

| 事实 | 证据 |
| --- | --- |
| 用户明确授权后启用 `technical_preview` 与 `enable_ebx_socket_server` 两个零字节标记；EBX V1.01.376s 出现 loopback 注册文件与监听 | `%APPDATA%/Weintek/EasyBuilder X/ai-sockets/<pid>.json`；`out/ai_socket/` |
| Socket 为 NDJSON、一连接一请求；`schema_version` 必须为字符串 `"1.4"`，ping 返回 pong；原生归档 Schema 为 `"1.1"` | `tools/ebx_ai_socket.py`；协议实测输出 |
| `exportScreenView → detectImportConflicts → importScreenView → getViewByScreenName` 回环约 0.108 s | `out/ai_socket/` 回环证据 |
| W4 的 8 个 Text/Numeric/Lamp/Button 可导入；冲突检查、导入、读回、导出、诊断约 0.5 s | `out/ai_socket/nobind_import/native_codegen_evidence.json` |
| `Text.text` / `Button.text` 不接受普通内联文字，只接受字符串库引用/索引引用/null；归档不能嵌入字符串库 | 实时 `displayString` Schema；首次导入拒绝记录 |
| 省略文字后 8 个控件成功；EBX 自动补字体、填充、边框、默认空事件 | `native_codegen_readback.json`、`native_codegen_export.json` |
| 缺失 `Variable://Project/<tag>` 保留占位但会阻塞编译 | `validbase_compile_timeout.png`；移除相同绑定后编译成功 |
| 有效基线编译 6.1 s、无绑定生成页编译 7.1 s；`.ebxobj` 约 81.5 MB | `after_f5_compile.png`；编译工具返回 |
| “编译中”是非模态进度窗，旧工具误报错误；修复后按产物稳定 + 进度窗关闭判定 | `ebx_mcp_server.py:ebx_compile` |
| `applyChangeset/set_event` 可设置既有按钮切屏；实体路径为 `报警与趋势/nav_主监控` | `out/ai_socket/set_nav_to_c2.json` |
| 离线模拟显示生成页，既有按钮可进入 C2，C2 生成按钮可跳转“参数设定” | `offline_sim_c2.png`、`offline_sim_params_from_c2.png` |
| 模拟器点击必须按白底画面包围盒换算并核对像素区域 | `offline_sim_bottom_zoom.png`、`offline_sim_nav_zoom.png` |
| 当前转换器按 tag 名生成 `Variable://Project/<tag>`；改 `tags[].address` 不改原生绑定 | `tools/test_ebx_native_codegen.py:test_address_changes_do_not_rewrite_native_tag_reference` |
| 原生 Socket/转换器与 MCP 模态框共 12 项离线测试 + 验证器 3 项通过 | `python -m unittest discover -s tools -p "test_ebx_*.py"` 等 |
| `ebx_open` 先处理已有模态框再激活主窗；丢弃按钮前缀匹配支持 `否(N) Alt+N` | `tools/test_ebx_mcp_open.py` |

### 13.1 字符串、Changeset 与真实变量绑定（2026-11-25）

| 事实 | 证据 |
| --- | --- |
| `displayString` 接受 `String://Project:ID[n]`、`{path,indexReference}`、`{path,indexReferences:{...}}` 与 `null`；普通内联字符串被拒 | 实时 Schema 与逐形式导入结果 |
| 原生归档 body 仅 screens/windows/diagnostics，不能携带字符串库；须先在目标工程用字符串表 CSV/XLSX 准备 ID | 原生 Schema 与字符串表入口实测 |
| `set_property` envelope 为 `schema_version/method/params.operations`；`entity` 用 `画面名/元件名`，不是 `Object://Screen:...` | `out/ai_socket/set_text_existing.json` |
| 已有 Project 变量 `rTempMeas` 可通过 `Variable://Project/rTempMeas` 成功绑定 | `out/ai_socket/project_variable_binding.json` |
| `all_ok=true` 可同时有未解析引用；完整成功还须检查顶层/操作级 success、unresolved_references 与 missing_references | `out/ai_socket/unresolved_import_shape.json` |
| 设备导出的 `Variable://[PLC_NX502]/GlobalVariables/<tag>` 原样改名回导报 `index_references_are_missing` | `out/ai_socket/device_exact_roundtrip.json` |
| 转换器新增严格导入成功判定，20 项 Socket/转换/验证/MCP 离线测试通过 | `tools/ebx_native_codegen.py`、`tools/test_ebx_native_codegen.py` |

### 13.2 既有画面增量补丁与官方批量边界（2026-11-25）

| 事实 | 证据 |
| --- | --- |
| 同名 `importScreenView` 不替换既有画面，而创建 `名称 (2)`；既有画面增量修改必须走 Changeset | 原生导入实测；重复画面已删除并保存 |
| `tools/ebx_native_patch.py` 实现 `ebx-native-patch/1.0`：capture、dry-run、apply、canonical SHA-256 基线、before 检查、幂等、写前快照、写后回读与尽力回滚 | 工具源码；`out/ai_socket/native_patch_*` |
| MVP 仅 root 层 Text/Numeric/Lamp/Button；支持 set_property/set_event/add_entity/单独 remove_entity | 18 项补丁离线测试 |
| 几何属性在补丁中用整数，原生 Changeset 用字符串；padding 用四边整数对象；变量引用用 `{path}`；tag 简写自动补 `Variable://Project/` | 真实回读；tag/padding 回归测试 |
| Changeset 非原子；失败时前序操作可能生效。删除无法自动恢复，必须单独执行并保留工程备份 | 原生逐项结果与工具失败语义 |
| 新增 Text/Numeric/Button，含字符串引用、Project 变量与切屏事件，展开 19 个原生操作约 0.154 s；回读全部 satisfied | `native_patch_live_add.json` |
| 同一补丁重复执行返回 noop；Text/Numeric/Button 分别删除约 0.068/0.0592/0.035 s，清理后哈希恢复原值 | `native_patch_live_remove_*.json` |
| 既有 Numeric 六项几何恢复约 0.0497 s，回读全部 satisfied | `native_patch_live_restore.json` |
| MCP v0.5.0 增加克隆/查询/快照三个薄封装，共 29 工具；不自动启用预览 | `ebx_mcp_server.py`；MCP 封装测试 |
| 完整离线回归 61 项通过：Socket 5、codegen 11、patch 18、MCP native 9、reuse 11、MCP open 3、validator 4 | unittest 实测输出 |
| 字符串表官方支持 CSV/XLS/XLSX；表头、编码、重复 ID 行为未记载 | V1.01 手册 §8.2.3；W5 官方批量报告 |
| 设备标签导入受驱动条件限制，不是通用变量 CSV 承诺；智慧批次可套用共用属性/事件/方法，直接改地址未证实 | 官方手册/产品页；W5 报告 |
| 自定义模板只证实工程内复用和同步，未找到独立导出或跨工程部署格式；`ebxtool.exe` 仅版本与审计校验 | 官方手册；W5 报告 |

### 13.3 原生画面复用、轻量查询与快照（2026-11-25）

| 事实 | 证据 |
| --- | --- |
| 原生归档可深拷贝源画面，仅改 `name` 后把一个或多个副本一次导入；windows、对象、事件和引用保持原样 | `tools/ebx_native_reuse.py`；真实双副本导入 |
| 克隆逐画面 `getViewByScreenName` 回读，比较仅排除 `name` 的 canonical SHA-256；对象、事件、绑定或几何变化均失败 | 两个副本 8 对象，哈希均等于源 `d7eeef7f…` |
| 两个 8 控件副本约 1.53 s，严格导入检查通过且无未解析/缺失引用 | `out/ai_socket/native_clone_*_evidence.json` |
| 克隆不自动重定向切屏目标；源画面内部导航被完整保留 | 归档仅改 name；导航重定向未实现 |
| `queryObjects` 只返回名称/类型/x/y；全工程 133 对象约 0.024 s | `out/ai_socket/` 查询证据；原生 Schema |
| `getSnapshot` 生成 PNG；工具复制到项目快照目录并记录 SHA-256，两张副本截图哈希一致且首张视觉正常 | `out/ai_socket/snapshots/Z_P7_CloneA/B_*.png` |
| 导入/回读失败时可能已有部分副本；工具保留证据但不自动删除，需 EBX 人工清理 | 失败语义与离线回归测试 |
| Socket 自动发现端口后缓存；连接失败清除自动端口，下次调用重新发现，显式端口不改变语义 | `tools/ebx_ai_socket.py`；两项 Socket 回归测试 |
| MCP v0.5.0 增加 clone/query/snapshot 三个工具，共 29 工具 | `ebx_mcp_server.py`；9 项 MCP native 测试 |
| 删除两个临时副本并保存后源哈希不变、克隆不存在 | `tools/del_screen.py`；清理后回读 |
| 欢迎页无 Ribbon 文件后台；`ebx_open` 检测无工程时改点工具栏「打开」(54,27)，真实打开保存工程成功 | `ebx_mcp_server.py`；欢迎页打开回归测试 |

**W6 官方批量核验（只读研究，未操作 EBX）**：字符串表官方支持 CSV/XLS/XLSX，但表头、编码、重复 ID 等未记载，可靠 AI 生成格式尚未建立；保守路线是先在 EBX 导出目标表，保留表头/编码由 AI 编辑，再在工程副本小样本回导核验，此 round-trip 尚未实测。智慧批次可套用共用属性/事件/方法，直接批量改地址未证实。自定义模板只证实工程内复用与同步，未找到独立导出/跨工程部署格式。来源：`https://www.weinview.cn/storage/file/20260916/1789531034133350.pdf`、`https://www.weinview.cn/EasyBuilderX`、`https://www.weinview.cn/cpdt/3654.html`、`https://www.weintek.com/Software/EasyBuilder/EasyBuilderX`、`https://www.weinview.cn/rj`。

**仍未验证**：字符串表最小 round-trip、异构元件地址批量修改、受支持驱动的标签导入矩阵、跨工程模板保真度、复杂控件与群组增量补丁。

**未验证**：字符串库/Project 变量自动创建；设备 URI 直接回导与 `tags[].address` 批量改写；任意复杂画面的完整逆向导出；报警/趋势/动画/宏保真度；其他 EBX 版本/机器；JS Object/Action、require、PLC 读写与 Canvas。

## 14. 官方 JSON 规范核查、安全导入与分层 MCP（2026-11-25）

| 事实 | 证据 |
| --- | --- |
| 未找到威纶通公开的完整 EasyBuilder X Screen View JSON / AI Socket 格式规范 | 官方产品页 `https://www.weinview.cn/EasyBuilderX`、操作手册列表 `https://www.weinview.cn/czsc`、软件列表 `https://www.weinview.cn/rj`、文件菜单教学 `https://www.bilibili.com/video/BV1r2HF64Edz`、物件导向设计 `https://www.weinview.cn/cpdt/3654.html` |
| 官方公开材料能证明对象属性/事件/方法、按钮事件、字符串表、模拟等能力，但不能证明本工具的归档字段与 Socket 方法 | 官方手册与产品资料；手册全文未完成完整核验，因此只结论为“未找到”，不结论为“不存在” |
| 本机 `getScreenViewJsonSchema` 返回 Draft 2020-12，`$id=https://weintek.local/schema/screen-view.schema.json`，接受归档 `"1.1"`/`"1.0"` | `out/ai_socket/getScreenViewJsonSchema.json`；`jsonschema.validators.validator_for()` 选择 Draft202012Validator |
| Socket 响应 envelope 的 `schema_version` 是字符串 `"1.4"`；归档版本是 `header.schemaVersion` | 原始 Socket 响应；首次转换器只取 result，误记 null，现已保留 envelope |
| 四个已保存原生归档通过实时 Schema；当前 Text/Numeric/Lamp/Button 映射未发现结构格式错误 | `out/ai_socket/*.native.json` 与实时 Schema 离线校验 |
| 旧转换器检测冲突后仍可能导入，而本机同名导入会创建 `名称 (2)` | 原生导入实测；`detectImportConflicts` 与导入调用顺序审计 |
| 修复后 `has_conflicts` 或 `conflict_count` 非零即返回 `IMPORT_CONFLICT`，不执行导入；dry-run 不写 EBX | `tools/ebx_native_codegen.py:import_archive`；冲突与 dry-run 回归测试 |
| 原生导入缺 `jsonschema` 时 fail-closed；实时 Schema 本身也先 `check_schema()` | `validate_native_schema()`；依赖缺失与非法 Schema 回归测试 |
| 成功判定严格检查顶层/Changeset/操作级 `success is True`、非空且合法的 `per_operation`、三层未解析/缺失引用；合法匿名操作保留，之后双重回读 | `import_succeeded()`、`getViewByScreenName`、完整 `exportScreenView`；缺失/空/畸形/非布尔/失败/引用与回读不符回归测试 |
| 新增 `ebx_native_generate` / `ebx_native_import` MCP 薄封装；生成不连接 EBX | `ebx_mcp_server.py`；MCP native 测试 |
| MCP v0.6.0 共 31 个注册工具，`tools/list` 仅 4 个入口；七领域打标签，旧名直调仍可用 | 隔离 HTTP 服务、`ebx-mcp-smoke-test.py`、`tools/test_ebx_mcp_catalog.py`、`tools/test_ebx_native_codegen_mcp.py` |
| 初始工具目录序列化字节 11,793 → 1,664，减少 85.9%；不等于实际 Token/账单降幅 | 对 31 个注册工具与 4 个可见工具的 name/description/input_schema/output_schema JSON 字节求和 |
| 内置 BM25 对中文不足，因此增加中文别名和评分；精确名 > 前缀 > 子串 > 别名 > 描述/参数/领域 | `tools/ebx_mcp_catalog.py:TOOL_ALIASES`；“增量补丁”首条必须命中 patch apply 的回归测试 |
| 2026-11-28 历史时间点离线窄回归 86 项 EBX + 4 项验证器通过；当前安全窄基线为 116/116（99+8+9；任务 #14–#16 未复跑；#17 复跑 99/99；#20 复跑 109/109；#21 于 2026-11-29 复跑 116/116） | `python -m unittest discover -s tools -p "test_ebx_*.py"`、`test_validate_screen_json.py`、`test_validate_cmtp_intermediate.py`；不使用全量 `test_*.py` 发现 |
| 真实 dry-run 对既有画面 `示例验证画面` 返回 Schema 有效、`IMPORT_CONFLICT`，未执行导入 | `out/ai_socket/p8_dryrun/native_codegen_evidence.json` |

**仍未验证**：其他 EBX 版本的预览 Schema、原生导入的事务性、完整复杂对象保真度、公开规范是否存在于未公开/后续官方渠道。

## 15. Skill 部署同步修复（2026-11-25）

- 旧 `tools/sync_skill.py` 只复制 `SKILL.md`，受保护部署目录没有 `references/`，因此 Skill 中指向 Guide、方案和台账的事实源路径不可用。
- 同步脚本升级为 0.2.0：同时复制 `SKILL.md` 与三份 references；支持项目根目录开发布局和发布包 `references/` 布局；复制后对四个文件逐一校验 SHA-256。
- 新增 3 项离线测试，覆盖开发布局、发布布局与部署漂移检测；2026-11-25 当时为 75 项 EBX + 4 项验证器 = 79 项，2026-11-28 为 86 + 4 = 90/90；2026-11-29 时安全窄回归为 116/116（99+8+9；任务 #14–#16 未复跑；#17 复跑 99/99；#20 复跑 109/109；#21 复跑 116/116）。

## 16. Qoder CN 交接审计与原生导入证据溯源（2026-11-27）

### 16.1 目标路线与实现边界

- 用户明确确认 EBX 可通过 Screen View JSON 创建控件并通过属性 changeset 编辑；这是目标写入主路线，最终交付仍须为可编辑 `.ebxprj`。
- 实时 editable Schema 有 32 个条目：29 个 widget/shape、Screen、Window、CustomWidget。当前本地 generator/patch/validator 离线实现 Text/Numeric/Lamp/Button/Rectangle/Ellipse、单画面、根层；Rectangle/Ellipse 共用形状映射，Ellipse 不支持 frameRadius，真实导入/回读/编译保真未验证。不得把 MVP 边界写成产品能力边界，也不得把 Schema 存在写成保真已验证。
- 完整 `.cmtp → .ebxprj` 仍被源侧 Screen/Window/Object/Property/Binding/Event/Action 提取与 Device/Variable/String/Resource bootstrap 阻塞。X10 的纯离线工具加固可独立推进；真实 source-backed 生成仍 blocked。

### 16.2 `per_operation` 与成功判据

- 53 次操作不是 53 个对象：包含 9 个命名创建与 44 个匿名属性/事件操作；50 次操作包含 9 个命名创建与 41 个匿名操作。
- 主 53 次案例有 3 个 `success=true` 但含未解析 Variable 引用的匿名操作（索引 28、34、43），顶层也有 3 条未解析引用；`all_ok=true` 不等于引用解析或可编译。
- `validbase53` 含相同 3 条未解析引用，不能作为绑定解析成功案例。
- `nobind50` 回读中的三个绑定属性为数值默认值；`no_bind50` 回读仍含 Variable URI，但出现 `名称 (2)` 创建、未加后缀名称回读及已记录冲突的异常组合。
- 主 53 与 `validbase53` 在 Screen 名归一化后逐条完全相同，验证结果却不同；操作记录不能解释该差异。
- `changeset_result.all_ok`、逐操作成功、未解析引用检查、双回读与完整导出是独立层次。2026-11-28 当前 `import_succeeded()` 已强制顶层/Changeset/操作级严格布尔成功、非空且合法的 `per_operation`，并检查三层未解析/缺失引用；合法匿名成功操作不被过滤。
- 真实响应没有期望总操作数，MCP 包装器也不传该契约，因此不能按对象数或 Screen 数猜数；精确操作数校验与完整额外操作检测仍为 `INCONCLUSIVE`。Patch helper 对自身操作列表的精确计数不能外推到 Screen View 导入。

### 16.3 历史冲突缺陷与证据时间线

- 项目文档记录旧代码检测到同名画面冲突后仍可能导入并创建 `名称 (2)`；当前代码在 `has_conflicts` 或 `conflict_count` 非零时于导入前中止，真实 dry-run 已证明该修正。
- 异常真实导入证据本地 mtime 为 2026-11-24 22:53–23:20；2026-11-25 22:35:45 的 `tools/ebx_native_codegen.py` 与测试 mtime 是**早期审计快照**，不是当前文件状态；Task #12 已于 2026-11-28 修改当前代码。因此“修正早于异常证据”的旧说法不成立，修正实际晚于这些证据。
- 旧冲突缺陷是 `no_bind50` 的合理候选解释，但缺少执行轨迹，不能认定为已证根因；它也不能解释两个 53 次案例的验证差异。
- 主导入、`nobind_import`、`no_bind_import`、`validbase_import` 四组的输入 `native_codegen_archive.json` 均缺失；仅 `p8_dryrun*` 保留 archive/evidence 配对。归档不能视为当前 gate/path 的原始输出。
- 三个 `p8_dryrun*` 均为 dry-run-only；`import:null`、无 `per_operation` 是预期结果，不表示真实导入失败或零操作。

### 16.4 会话记录范围与 X6 口径

- 会话记录 `<session-id>.jsonl` 的选定关键词索引有 161 条带时间戳记录：2026-11-25 43 条、2026-11-26 19 条、2026-11-27 99 条，没有 2026-11-24 匹配。早先扫描为 156 条；记录可追加且未保存不可变快照，不能把计数变化归因于特定动作。
- 最早可见匹配 line 116 是 2026-11-25 的 Explore 子任务结果，不是 2026-11-24 的真实导入执行证据。负面日期索引不能证明历史命令从未运行，原始执行路径仍未恢复。
- X6/CMTP-028 的权威 A0–A7 为：A0 身份结构、A1 源提取、A2 中间模型、A3 目标依赖、A4 对象写入、A5 可编辑持久化、A6 编译模拟、A7 回归知识。Plan 0.1.7 的旧顺序不得静默重定义历史 ID；后续 manifest 使用 X6 定义。
- X6 §7/§8 的“未打开源/未创建隔离工程/未执行写入编译模拟”是设计时点状态；后续 X7/X8 已部分执行这些动作，但仍为 PARTIAL，未达到端到端 PASS。

### 16.5 当前检查点与未决项

- 源 `.cmtp`、受保护 `.ebxprj`、宏桥接 `.ebxprj` 只读复核哈希未变；X8 `.ebxobj` 历史记录与当前磁盘哈希不一致，判 INCONCLUSIVE，不阻止离线 JSON 工具工作。
- EasyWatch Object List 是运行期监视/可写值/可执行宏入口，不是设计期完整对象导出；EBX“元件列表”是控件面板，不是对象列表导出。
- EBX 宏桥接保留源码但丢失周期元数据；`.ebm` 与元素方法有官方依据，周期触发仍须另行验证。
- 安全测试必须使用窄发现模式；`test_*.py` 全量发现会导入 UIA 脚本并操作/失败。当前安全窄基线为 `test_ebx_*.py` 99 项 + Screen JSON validator 8 项 + CMTP intermediate validator 9 项 = 116/116；任务 #14–#16 未复跑；#17 复跑 99/99；#20 复跑 109/109；#21 于 2026-11-29 复跑 116/116。109/109（94+6+9）与 99/99（86+4+9）是上一轮基线，90/90（86+4）是 2026-11-28 历史基线，79/79 是 2026-11-26 历史基线。
- UI 锁仍为 `LOCKED/main-session`；最近 EBX/EBPro 窗口存在 offscreen accessibility surface，未保存、编译和模态状态未知。本审计未执行 UI 或 Socket 写入。

## 17. 离线导入门禁与复用调用方加固（2026-11-28）

- **范围**：Task #12 只修改 `tools/ebx_native_codegen.py`、`tools/ebx_native_reuse.py` 及两份对应纯测试；未启动/聚焦/关闭 EBX 或模拟器，未调用 `ebx_*`、UIA、截图、鼠标或键盘，未执行真实导入，未写任何 `.ebxprj`、源 `.cmtp`、受保护工程、`.push/`、`.planning/` 或 UI 锁文件。
- **共用 gate**：`import_succeeded()` 现拒绝非字典结果、非严格布尔顶层成功、非字典 Changeset、非严格布尔 `all_ok`、缺失/非列表/空 `per_operation`、非字典操作及非严格布尔操作成功。导入结果、Changeset、操作三层的 `unresolved_references/missing_references` 若显式出现，必须为空列表。
- **匿名操作**：历史真实响应中的匿名属性/事件操作可合法成功；当前不按对象数或 Screen 数猜操作数，也不过滤匿名记录。命名创建和匿名操作使用同一严格成功/引用判据。
- **reuse 修复**：删除 `{"success": True, **imported}` 的伪造成功做法，直接校验真实结果；在提取 `changeset_result/missing_references` 前做类型检查，畸形结果返回 `import_succeeded=False` 与结构化失败，不再提前抛类型异常。克隆回读指纹仍独立判定，任一失败最终 `ok=False`。
- **独立回读**：codegen 最终成功同时要求导入 gate、`getViewByScreenName` 与完整 `exportScreenView` 回读通过；导入 gate 失败时在回读前返回 `IMPORT_FAILED`。reuse 在 gate 失败后仍可采集回读证据，但不把导入成功升级为克隆成功。
- **操作数边界**：没有找到 Screen View 期望总操作数的可审计来源，真实响应和 MCP 包装器均无该契约；精确计数与完整额外操作检测保持 `INCONCLUSIVE`。当前采用最小严格拒绝策略，不宣称已检测全部额外操作。
- **纯回归**：新增 11 项（codegen 6、reuse 5）。2026-11-28 命令复跑 EBX `Ran 86 tests / OK`，Screen JSON validator `Ran 4 tests / OK`，当时合计 90/90；当前安全窄回归为 116/116（99+8+9），任务 #14–#16 未复跑；#17 复跑 99/99；#20 复跑 109/109；#21 于 2026-11-29 复跑 116/116。`Tool ebx_screen_open not listed by server...` 为警告，mock 原生归档输出不是实时 EBX 证据。
- **下一步**：X10 的离线 import gate 加固已完成；继续按对象家族同步输入 validator、generator、patch、`verify_readback`、reuse 与纯回归。真实 source-backed X10 仍 blocked，任何真实写入前必须重新核锁、一次性工程、进程/窗口和 Socket 注册表。

## 18. EBPro `.EDE` 静态功能族审计（2026-11-29）

- **范围与安全**：Task #17 只读核查 EBPro 可执行文件、既有字符串清单、项目根与安装根的样例/文本，以及独立静态重算；未启动/关闭/聚焦 EBPro 或 EBX，未调用 UI、模拟器、UIA、鼠标、键盘或桌面 MCP，未修改工程、未上传文件、未安装依赖、未操作 Git，未执行 `.EDE` 导出测试。
- **精确线索**：EBPro 镜像 `65,842,112 B`，SHA-256 `59fb29d8a4aa96a3f2dad7e59301e6ee7197c6d43ab1bf79c0f135bc1eaf8f86`。三处精确字符串为 UTF-16LE `0x02350540 Import/Export Files (*.CSV;*.EDE)|*.csv|`、UTF-16LE `0x0235063c Weintek BACnet Export Vserion`、ASCII `0x02350480 Weintek BACnet Export Vserion : 1.00`；历史清单对应行 1407、1408、178。
- **静态引用边界**：三个目标各有 1 个原始直接绝对地址引用，修正后的独立比较为 3/3 精确匹配；引用均位于 `.text` 且前导字节为 `0x68`，与 x86 `push imm32` 模式一致。原始地址出现次数不是语义调用、调用图边或对话框归属证明。
- **邻近字符串**：修正后的 UTF-16LE 邻域包含 `aBACnetTags`、`keyname;device obj`、`keyname;device-obj`、`DEVICE_ID,OBJECT_TYPE,INSTANCE,OBJECT_NAME,DESCRI`、`Invalid object name`、`Unsupported data type`；既有 ASCII 邻域在 `ButtonExportAll` 后 168 B 处出现 `BACnet MS/TP Tag Manager`。这些是 BACnet/Tag/Address 功能族共现证据，不是 Screen/Object 导出证据。
- **发现列表缺陷与修正**：原 `ede_static_audit.py` 的发现循环把 `extract_strings()` 返回的字典当作二元组解包，实际 `text` 变成字面键 `"text"`，因此稳定复现空列表；无 `.pyc` 缓存且新反汇编确认当前源码含 `UNPACK_SEQUENCE 2`。修正版按字典字段读取并与独立提取逐条一致：241/241（UTF-16LE 34 + ASCII 207）。241 是宽泛字符串模式匹配数，不是 241 个导出器、对话框、调用或设计对象。
- **独立重算口径**：`independent-recompute.json` 为 39 项中 35 通过、4 失败（35/39）。其中 3 项因验证器读取不存在的 `direct_references` 键而得到 `expected=None`，正确字段 `direct_absolute_references` 的另项比较为 3/3；第 4 项是原脚本发现列表 0 对独立 241 的真实缺陷。原审计与重定向重跑 JSON 相同，修正版除发现列表外与原审计相同；`RESULT=PASS audit_completed` 只表示审计执行完成。
- **样例盘点**：声明并实际搜索的项目根、EBPro 安装根及 bundled demo/template 范围内 `.EDE` 样例为 0；安装侧盘点有 16 个 BACnet 命名文件和 11 个普通 Data Type CSV。该阴性结论不扩展到未搜索目录或全机，也不证明 `.EDE` 不存在。
- **报告与完整性**：`work/cmtp-conversion/20261129-144911/EDE-STATIC-AUDIT-RESULT.md`，16,181 B / 404 LF-only 行，SHA-256 `1359f287fc958d36fb130a4cece1080e8eebe7ff5236b9fc84772e1f80f32715`；报告引用的 9 个既有产物大小与 SHA-256 均独立复核一致，原脚本、原审计、独立重算与重跑产物的受保护哈希未变。
- **判定**：审计执行 PASS；功能族判断仍 INCONCLUSIVE，但 BACnet/Tag/Address 导入导出假设获得更强支持；精确所属对话框与可访问导出范围均 INCONCLUSIVE；未建立 Screen/Window/Object/Geometry/Property/Binding/Event 完整设计模型导出通道。路线仅按 `EXCLUDED_AS_COMPLETE_DESIGN_OBJECT_EXPORT_ROUTE` 排除，不证明 `.EDE` 仅属于 BACnet，也不撤销 EBX Screen View JSON 目标写入结论。
- **下一步**：不重复同一字符串搜索；只有出现新的文件内容样例、精确对话框/槽函数归属或实际可访问导出证据时，才重新评估该路线。真实 source-backed 转换仍须先恢复源设计语义与目标依赖。

## 19. EBPro 顶层模块工程模型静态审计（2026-11-29）

- **范围**：Task #18 只读扫描 `%ProgramFiles%\EBpro` 顶层 113 个 `.dll/.exe/.ocx`，共 396,821,205 B，全部为可识别 PE；不包括 `driver/`、`firmware/` 子目录。未运行任何模块、未加载 DLL、未调用导出、未操作 UI/模拟器/Socket/UIA/鼠标/键盘，未修改工程、安装依赖、上传或推送 Git。
- **新模块命中**：8 个高特异性命中模块中，先前未审计的新模块为 `dserver.exe`、`opcua.exe`、`Qt5Qml.dll`。独立复算确认只有 `EasyBuilder Pro.exe` 含精确 `.cmtp/.emtp` 扩展名字符串。
- **`dserver.exe`**：12,105,152 B，SHA-256 `b46faa0fcd1bc3532e0145ccce36a78b202b7191221e96bade7d5a864274d050`；仅导出 `optarg/opterr/optind`。含 `ProjectFile::open/get_window/get_global_ftp_setting/get_label_array/get_label` 与 `ProjectContent::Design::get_property`。
- **`opcua.exe`**：13,834,688 B，SHA-256 `bb6a994ff9da2ed7ce6a1551f2f69bde75af6bc293a16bed82544c7a79f1b6da`；无导出目录。含 `ProjectFile::open/get_window` 与 `ProjectContent::Design::get_property`。
- **符号族**：113 个模块中仅 7 个出现上述前缀；完整集合只有 5 个 `ProjectFile` 方法名和 1 个 `Design::get_property`，精确导出匹配为 0。未恢复 `get_screen/get_object/get_geometry/get_event` 等完整设计模型访问器。
- **原始引用**：`dserver.exe` 5 个、`opcua.exe` 2 个完整字符串 VA 引用均位于 `.text` 且前导 `0x68`；字节形态与 `push imm32` 参数一致，结合源路径/函数名/行号式立即数，更像日志/断言 instrumentation。未做语义反汇编，不能认定为方法调用或 API。
- **Qt 排除**：`Qt5Qml.dll` 的 29 个匹配导出全部含 `QQmlObjectModel`，是 Qt QML 对象模型 API，不是 EBPro 工程模型。
- **`.mtp` 线索**：EBPro 字符串确认接受 `.emtp;.cmtp;.mtp`，但 `%ProgramFiles%\EBpro` 与项目根递归搜索均无 `.mtp` 样例；公开检索未找到直接下载样本，官方 Demo Projects 页面要求登录。48 个既有样本只覆盖 `.cmtp/.emtp`，不能外推 `.mtp` 结构。
- **报告与复算**：`work/cmtp-conversion/20261129-212149/MODULE-MODEL-STATIC-AUDIT-RESULT.md`，9,338 B / 216 LF-only 行，SHA-256 `4c624fb6bcc89762ad18d0261efcf3edfdeada00a525dbfadfcfd20dfcf1bf54`。首轮独立验证器 17/19，两项失败为子串定位与 Qt 期望值写错；修正版保留首轮记录并复跑 19/19。PASS 只表示静态事实一致。
- **判定**：`audit_completion=PASS`；`accessible_api=NOT_ESTABLISHED`；`cmtp_loader=NOT_ESTABLISHED`；`design_object_semantics=NOT_ESTABLISHED`；路线 `INCONCLUSIVE / STATIC_CLUES_ONLY`。不把 `dserver.exe` / `opcua.exe` 提升为主转换路线，不重复相同顶层模块搜索。
- **下一步**：只有获得真实 `.mtp` 样例、可访问接口说明或具体序列化证据时才重新评估；真实 source-backed 转换仍须先恢复源设计语义与目标依赖。

## 20. EBPro `.mtp` 公开样例与下载机制调查（2026-11-29）

- **范围与安全**：Task #19 只读抓取官方 Demo Projects 页面 HTML、做定向网络检索和本地文件搜索；未登录、未输入凭据、未运行下载内容、未操作 EBPro/EBX UI、模拟器、Socket、UIA、鼠标、键盘或桌面 MCP；未修改工程、安装依赖或推送 Git。
- **本地样例**：`%ProgramFiles%\EBpro` 与 `<repo>` 不区分大小写递归搜索 `.mtp`，结果为 0。阴性结论只适用于这两个实际搜索根。
- **官方页面**：`https://www.weintek.com/Download/DemoProject` 未登录 HTML 为 249,728 B，SHA-256 `220e1e59e90074733ca7d872f324d621148ca7efac9ef16c399c6e326bf2ea7e`；包含 126 个演示卡片、126 个下载模态锚点和 126 个 `.png` 资源，`.mtp/.cmtp/.emtp/.ebxprj/.zip` 链接数为 0。页面明确显示未登录，下载锚点只打开登录提示；不能据此证明登录后无下载端点。
- **公开检索**：官方手册/FAQ 确认 `.mtp` 项目扩展名；定向查询未找到可直接下载的 `.mtp` 样本、公开容器规范或解析器；GitHub/Gitee 的 `EasyBuilder Pro + .mtp` 查询无结果。搜索无结果不等于互联网不存在样本。
- **分析器修正**：首版把 `card-img/card-body` 计入卡片得到 504；第二版类名拼写错误得到 0；最终版按实际卡片类名得到 126，与下载模态和图片资源数一致。三个版本与输出均保留。
- **报告与复算**：`work/cmtp-conversion/20261129-214458/MTP-PUBLIC-SAMPLE-RESULT.md`，6,900 B / 194 LF-only 行，SHA-256 `45e1e1d62ad340538642990502a272c7d00035390f3fa43ca4c25d9684cc09e3`。独立验证 10/10，覆盖 HTML 身份、卡片/下载/图片计数、项目链接、未登录提示和本地 `.mtp` 缺失范围。
- **判定**：`investigation_completion=PASS`；`mtp_sample_acquired=false`；`mtp_format_conclusion=INCONCLUSIVE`；`route_disposition=SAMPLE_REQUIRED`。不根据扩展名猜测布局，不把演示图片当工程样本，不进行登录或凭据操作。
- **下一步**：只有用户提供 `.mtp`、可信直接链接，或用户本人完成官方登录并下载后，才记录哈希/信封/ZIP 检查并与 48 个 `.cmtp/.emtp` 样本做差分；在此之前不推进 `.mtp` 格式假设。

## 21. Rectangle 对象家族离线扩展（2026-11-29）

- **范围**：Task #20 只修改 `tools/validate_screen_json.py`、`tools/ebx_native_codegen.py`、`tools/ebx_native_patch.py` 及三份对应纯测试；未操作 EBX/EBPro UI、模拟器、Socket、UIA、鼠标、键盘或桌面 MCP，未修改任何工程、`.push/` 或 `.planning/`。
- **中间契约**：新增 `type=rectangle`、可选 `ebx_kind=矩形`；必填 `x/y/w/h`。支持 `frame_color/fill/style/frame_radius/rotation/visible/pinned/comment`，映射到 `frameColor/fill/style/frameRadius/rotation/visible/pinned/comment`。Rectangle 拒绝 `text/tag/readonly/task`，不静默忽略。
- **校验与生成**：颜色必须 `#RRGGBBAA`；线型限定 `solidLine/dashLine/dotLine/dashDotLine/dashDotDotLine/noPen`；`frameRadius` 非负整数；`rotation` 整数；可见/固定为严格布尔。生成归档通过仓库保存的实时 `out/ai_socket/getScreenViewJsonSchema.json` 离线校验。
- **patch 与回读**：`OBJECT_TYPES` 增加 Rectangle；整数、颜色、线型、布尔和注释属性规范化同步扩展；`add_entity/set_property` 使用同一契约；`verify_readback()` 比较 Rectangle 受支持属性。
- **回归**：2026-11-29 实测 EBX `Ran 94 tests / OK`、Screen JSON validator `Ran 6 tests / OK`、CMTP intermediate validator `Ran 9 tests / OK`，合计 **109/109**。新增 10 项纯测试（EBX 8、Screen validator 2）。
- **结果说明**：`coordination/results/X10-shape-offline.md`（后续 #21 已扩展 Ellipse，文件内容为当前统一 Shape 说明）。
- **判定**：离线生成/校验/patch/回读比较 **PASS**；真实导入、冲突检测、dry-run、双回读、完整导出、diagnostics、编译、离线模拟、保存重开与持久化均**未验证**。真实 source-backed X10 仍 blocked，精确操作数契约仍 INCONCLUSIVE。

## 22. Ellipse 与共用 Shape 映射（2026-11-29）

- **范围**：Task #21 只修改同一组 validator/codegen/patch 与纯测试；未操作任何软件 UI、模拟器、Socket、UIA、鼠标或键盘，未修改工程。
- **复用**：抽出 `SHAPE_PROPERTY_MAP`，Rectangle/Ellipse 共用 `frame_color/fill/style/rotation/visible/pinned/comment`；`RECTANGLE_PROPERTY_MAP` 额外增加 `frame_radius`。Ellipse 明确拒绝 `frame_radius`。
- **契约**：新增 `type=ellipse`、可选 `ebx_kind=椭圆`；两类 Shape 都拒绝 `text/tag/readonly/task`。生成归档通过保存的实时 Screen View Schema 离线校验。
- **回归**：2026-11-29 实测 EBX `Ran 99 tests / OK`、Screen JSON validator `Ran 8 tests / OK`、CMTP intermediate validator `Ran 9 tests / OK`，合计 **116/116**。本任务新增 7 项纯测试（EBX 5、Screen validator 2）。
- **结果说明**：`coordination/results/X10-shape-offline.md`。
- **判定**：Ellipse 离线生成/校验/patch/回读比较 **PASS**；真实导入、编译、模拟、保存重开与持久化**未验证**。真实 source-backed X10 仍 blocked。

## 23. Qoder 暂停存档点接手与正文结构探针（2026-12-02）

- **来源**：Qoder 会话 `<session-id>`（标题 `EasyBuilder工程转换调研`）于 2026-12-01 21:29 按用户要求暂停并存档；用户 2026-12-02 要求 WorkBuddy 接手。
- **恢复方式**：原探针 `c07880ed…23c1` 未改动；复制到 `work/cmtp-conversion/20261202-194520/` 后修 4 处：输出目录隔离、未闭合 `SyntaxError` 死行、无引用 `payloads` 死代码、控制组 needle 首字节被改导致 1/7 假失败。
- **实测**：`py_compile` PASS；探针退出码 0，`controls_ok=true`；源文件 SHA-256 运行前后不变。坐标只在 `absolute = 38 + byte_offset` 命中；10 条 48 B 步长记录；绝对 `[939029, 939413)` 为 8 个 48 B 全等块，最小周期 48；10 条 32 B parity0 负载完全相同且偏移全 `mod 16 = 6`；前 2 MB 的 48 B 相等率 0.463026 vs 随机 0.00390625。
- **产物**：`BODY-STRUCTURE-PROBE-RESULT.md`、`body-structure-probe.json`（`3dc5d258…6121`）、`body_structure_probe.py`（`d38604c8…c906`）、`segment_period_map.py`、`segment-period-map.json`（`8dc89f95…cb7`）、`manifest.json`；详见 CMTP-048。
- **续跑分段图**：62 个 64 KiB 块 × 5 步长，对照通过；48 B 在 58/62 块 >0.01（中位 0.167069），432 B 在 56/62 块 >0.01（中位 0.201048）；主导步长 48=29、432=16、96=11，前半段 48/96 为主、后半段 432/48 混合。周期结构随区段变化，记录边界仍 INCONCLUSIVE。
- **判定**：只读结构探针 **PASS**；对象语义、压缩/加密与可逆性 **INCONCLUSIVE**；X9 与真实 source-backed X10 仍 blocked；无 `.cmtp → .ebxprj` 交付物；未启动 EBPro/EBX，未用 UI/UIA，未做真实 EBX 写入。

## 24. 记录边界统计与 EB Pro「检视」路线（2026-12-02）

- **范围**：接 CMTP-048 的下一步。前半段为纯离线字节统计（未启动软件、未用 UI/UIA）；后半段在用户授权的 UI 锁下，用一次性 `.cmtp` 副本操作 EBPro「检视」功能区并截图。两段均未修改源工程、未保存、未编译、未连接 HMI/PLC、未启动 EBX、未做真实写入。
- **记录边界统计**：`record_boundary_stats.py` / `record-boundary-stats.json`（`7ddf89e1…791c` / `466a0fad…c37b`），`py_compile` PASS、退出码 0、`controls.ok=true`。步长 48 有 4,989 条 `>=48 B` 游程、最长 8,608 B；步长 16 有 3,722 条、最长 8,640 B。起点 `mod 48=0/16/32` 与 `mod 16=0` 集中；前 2 MiB 远多于后 2 MiB。随机 1 MB 对照 0 条，精确 48 B 周期对照 1 条且最长 999,952 B。
- **统计边界**：结果支持 16 B 对齐与 48 B 周期性，但相等游程不是记录头/对象边界；432 B 层级、压缩/加密、字段语义与对象映射仍 INCONCLUSIVE。不能据此设计“已验证”的记录解析器，X9/真实 X10 保持 blocked。
- **检视路线实测**：基线复选框为 `公共窗口` 未选、`元件地址` 已选、`触控区域` 未选、`重迭窗口` 已选、`元件文字标签` 未选、`元件 ID` 已选、`批注` 已选。关闭 `元件地址` 后只剩 `SW_x`；关闭 `元件 ID` 后只剩 `LW-xxx`。可读关联为 `SW_1 (LW-100)`、`SW_0 (LW-200)`、`SW_2 (LW-101)`、`SW_3 (LW-102)`、`SW_4 (LW-103)`、`SW_5 (LW-190)`。
- **阴性观察**：开启 `元件文字标签` 未在采样区域看到可区分的额外标签，判 INCONCLUSIVE；点击中央图片对象只出现选中框，UIA 快照未给出对象类型、几何、属性、事件或绑定。可见标签清单不是完整对象清单。
- **报告与证据**：`work/cmtp-conversion/20261202-201932/INSPECT-ROUTE-ASSESSMENT.md`；同目录 7 张原始截图与 2 张派生放大图，报告列出逐文件字节数与 SHA-256。源 `.cmtp` 与两份一次性副本 SHA-256 均为 `889bb39d…bdcb3b`；20:36 复查 EBPro 无残留进程。
- **判定**：检视路线窄范围 **PASS**（部分 ID/地址关联）；完整对象模型 **INCONCLUSIVE/BLOCKED**；EBX JSON 生成与导入 **BLOCKED/NOT PERFORMED**。不虚构对象、不导入半成品、不跳过 A0–A7。
- **交接**：UI 锁已释放（2026-12-02T20:36+08:00）；后续任何真实 EBX 写入须重新获取锁并使用全新一次性工程。详见 CMTP-049/050。

## 25. EBX Screen View JSON 真实导入验证（2026-12-02）

- **触发**：用户追问“这个是不是导入 EBX 的 JSON 文件，自己导入验证一下，然后根据验证结果做优化”。右侧打开的 `INSPECT-ROUTE-ASSESSMENT.md` 是报告，不是 JSON；本轮另建 synthetic 候选。
- **候选**：`work/cmtp-conversion/20261202-201932/inspect-label-candidate*.screen.json` 使用 `ebx-screen/1.0`，6 个 `Rectangle` 仅作为证据标记，`comment` 写入 6 个已确认标签；几何合成，无 tags/events/resources。
- **验证链**：离线 validator PASS → native codegen PASS → `getScreenViewJsonSchema` Draft202012Validator/1.4 → `detectImportConflicts` 0 冲突 → 真实 `importScreenView`。一次性工程 `inspect-validation.ebxprj` 哈希 `a81af17d…a8aa0b`，关闭前后不变；未保存、未编译、未连接 HMI/PLC。
- **第一次结果**：`import.success=true`、`changeset.all_ok=true`、79 操作、无 unresolved/missing references，6 个 comment 正确；但 `verify_readback` 与 `verification_full` 各报 6 条 `rotation 不一致`，总门禁 FAIL。根因是生成器输出整数 `0`，EBX 回读规范化为 `"0deg"`。
- **优化**：`tools/ebx_native_codegen.py` 升 0.2.2，`Rectangle`/`Ellipse` 的 rotation 输出 canonical `"Ndeg"`；测试期望值同步；`native-screen-view.md` 增补说明；29 个 codegen 测试 OK。
- **第二次结果**：新画面 `检视标签验证_02` 避免冲突；dry-run `DRY_RUN_OK`；真实导入 `IMPORT_OK`，79 操作成功；主回读与完整导出回读均 `ok=true`、errors=[]；`diagnostics.cleanup_strict=true`。截图显示两个验证画面名均在画面树。
- **证据**：`work/cmtp-conversion/20261202-201932/EBX-IMPORT-VALIDATION-RESULT.md`，含逐文件哈希、命令、失败根因与边界；截图 `before-import.png` / `after-import.png` / `close-prompt.png`；证据目录 `ebx-import-validation/dryrun-evidence*/` 与 `import-evidence*/`。
- **判定**：Screen View JSON **导入管线 PASS**（synthetic fixture）；完整对象模型与 source-backed 转换仍 **BLOCKED**；未做保存/重开/编译/A0–A7 全量验收。详见 CMTP-051。

## 26. <sample-project> UI 模板部分转换（2026-12-02）

- **触发**：用户要求“既然成功了，那尝试把这个转换成 EBX 的工程文件”，并要求把新知识更新到 `Skills\convert-ebpro-to-ebx` 与自制 EasyBuilderX-MCP 工具。
- **输入**：`<sample-project>.cmtp`（4,000,358 B，`889bb39d…bdcb3b`）与 `<sample-project>.pdf`（3,764,892 B，`82df636c…24e4e5`）。源文件未修改，EBPro 用同哈希一次性副本只读打开。
- **源侧证据**：EBPro 标题 `10 - 示例画面`；检视叠加层 6 个 `SW_x (LW-xxx)` 标签；底部 6 个导航文字在 UI 与 PDF 均可见。PDF 只作视觉基线，不提供几何/绑定证据。
- **转换**：生成 12 个 Rectangle marker（6 个 ID/地址，6 个导航），几何合成；导入 `示例画面_转换_01` 到一次性 `.ebxprj`。`IMPORT_OK` 后 Ctrl+S 落盘，哈希 `a81af17d…a8aa0b` → `f39da6db…4bb566`；关闭重开后 `getViewByScreenName` 回读 12 个对象及 comment 均保留。
- **交付**：`work/cmtp-conversion/20261202-2137-conversion/ebx-output/示例画面_部分转换.ebxprj`（59,779 B），报告 `CONVERSION-RESULT.md`，manifest `conversion-manifest.json`，证据目录含截图、标签裁剪、screen/native JSON、导入证据与重开回读。
- **工具更新**：`tools/ebx_native_codegen.py` 0.2.3 增加 `save_required` / `project_file_written` 与保存提示；`ebx_mcp_server.py` 0.6.1 的 native import / save-as docstring 写入“导入只写内存，必须落盘重开”；`Skills/convert-ebpro-to-ebx/` 四个文件同步 synthetic marker、保存门禁、rotation 规范化与证据边界。窄回归 29+8+24=61/61 PASS。
- **判定**：**PARTIAL**，`source_model_blocked=true`；交付物可打开/可编辑/已持久化，但不是完整 source-backed 转换。A3 BLOCKED、A6 INCONCLUSIVE、A1/A2/A5/A7 PARTIAL；X9 与真实 X10 仍 blocked。

## 27. 第 10 页 154 对象整页视觉重建（2026-12-04）

- **触发**：用户打开 CMTP-052 工程后反馈“只有简单几个框”，要求完整把第 10 页一整页转换成 EBX 画面并自行打开验证。
- **基线**：`page10-pdf-2.5x.png`（1024×600 逻辑，2.5× 渲染）与 `page10-words.txt`；源 `.cmtp` 副本 SHA-256 `889bb39d…bdcb3b`，PDF `82df636c…24e4e5`，均未修改。
- **生成**：`build_fullpage_candidate.py` 产出 154 个 `ebx-screen/1.0` 元素，覆盖顶栏、生产概览、运行监控、工序开关、机器区、右侧卷绕操作与底部导航；screen JSON `04ef37fa…95d0f7`，native `af50eb2f…86bc`。
- **发现与修复**：① 离线 Schema 校验曾误把 Socket 信封 `ok/result` 当 Schema 本体，修为解包 `result`；② `Text/Button.text` 只接受 String 资源引用，改用 `TextInput` 承载内联文字；③ 颜色须 `#RRGGBBAA`，写反导致红底；④ `fontSize` 回读规范化 `"Npx"`，生成器 0.2.5 直接输出规范值；⑤ `TextInput` 默认系统输入框底图使浅色字不可见，codegen 0.2.6 输出 `picture:null` 并把 `picture` 纳入回读核对。窄回归 66/66 PASS。
- **真实导入与持久化**：一次性工程 `fullpage-v3.ebxprj`；live schema 1.4、0 冲突、`DRY_RUN_OK`、`IMPORT_OK`、changeset `all_ok=true`、主回读与完整导出回读 154/154 零差异；Save As 落盘 40,356 → 497,730 B，SHA-256 `64f9acfb…833f18`；关闭重开后再次双回读 154/154 零差异且 `picture:null` 保留；重开截图确认深色主题、文字清晰、各区块齐全。
- **交付**：`work/cmtp-conversion/20261202-2204-fullpage/CONVERSION-RESULT.md`、`conversion-manifest.json`、`ebx-output/fullpage-v3.ebxprj`、`v3-reopen-fullpage.png`、`verify_reopen_v3.py` 与 dryrun/import 证据目录。
- **工具/技能同步**：`tools/ebx_native_codegen.py` 0.2.6、`ebx_mcp_server.py` 0.6.2、`Skills/convert-ebpro-to-ebx/` 的 SKILL / native-screen-view / acceptance-and-rollback、知识库 CMTP-053。
- **判定**：整页视觉重建与持久化 **PASS**；源对象模型、地址绑定与事件 **BLOCKED**；A3 BLOCKED、A6 INCONCLUSIVE、整体 **PARTIAL**（`source_model_blocked=true`）。X9/真实 source-backed X10 仍 blocked，不得把本工程升级为 full PASS。详见 CMTP-053。

## 28. 通用 EBPro→EBX 转换 Skill（2026-12-04）

- **触发**：用户要求把第 10 页做法整理成适用于所有 EBPro 工程转 EBX 工程的通用 Skill，不是只适用于某一个画面。
- **改造**：`Skills/convert-ebpro-to-ebx` 从单页经验升级为通用流水线；新增与工程无关的 `ebx-screen-spec/1.0`、三态 `claim`（source_backed / visual_reconstruction / marker）、多画面决策树、7 个参考文档与 4 个模板。
- **脚本**：`scripts/source_inventory.py`、`build_screen_from_spec.py`、`batch_import.py`、`verify_reopen.py`；均不写死工程名、画面名、页数或端口。4 个脚本 `py_compile` PASS，CLI 冒烟通过。
- **实测**：两个测试画面（含 `source_backed` 导航按钮）生成后通过中间格式校验与原生 Schema 校验；发现并修复“Button.text 必须是 String 资源引用”，spec 增加 `text_ref` 约束。技能结构 `quick_validate.py` 报 “Skill is valid”，`package_skill.py` 生成 `dist/convert-ebpro-to-ebx.zip`（SHA-256 `6dfdda41…ac2495`）。
- **落点**：项目级 `<repo>/skills/convert-ebpro-to-ebx`；用户级 `<user-skills>/convert-ebpro-to-ebx`。两处文件哈希一致；后续修改需双向同步并重打包。
- **判定**：通用 Skill 结构/脚本 **PASS**；不提供 `.cmtp` 完整对象模型解析器，source-backed 仍受源证据限制，视觉重建仍为 PARTIAL 近似。详见 CMTP-054。

## 29. 第 10 页多状态迁移：状态颜色 + String 状态文字（2026-12-05）

- **触发**：用户要求把 EBPro「常用」状态选择器 S0/S1/S2/S3… 下控件的颜色与文字差异迁移进 EBX，且规定“某状态之后整页无变化即停止”。
- **状态取证**：S0/S1/S2/S3 逐状态截图 + connected-component diff：S0 已待机（橙点/灰徽章/关开关/灰导航）、S1 运行中（绿点/蓝开关/橙导航）、S2 仅三工位徽章变红“故障停机”、S3 与 S2 diff=0 → 停止。见 `STATE-DIFF-RESULT.md`。
- **能力探针**：`Lamp`/`Switch` 原生 `stateCount` + `fill`/`fontColor` 数组实测保留；`TextInput` 状态数组被冲突检查拒绝（`states_count_mismatch`）；`Switch.readValue` 在 `readWriteValueSeparated=false` 时 `property_inactive`；全等密集数组被 EBX 回读折叠为标量。
- **状态文字突破**：此前 comment 兜底的逐状态文字问题本轮解决——`Lamp.text` 状态数组接受 `String://Project:ID[n]`；String Library 通过 UI 自动化（双击单元格 + Ctrl+A/Ctrl+V + Enter）可靠写入，`setup_strings.py` 5/5 行一次成功（ID 0=运行中 1=故障停机 2=已待机 3=登录 4=注销）。
- **实弹导入**：重开干净 `fullpage-v3.ebxprj` → `setup_strings.py` 建资源 → dry-run `DRY_RUN_OK` 0 冲突 → 导入 `IMPORT_OK`：2099 operations、`all_ok=true`、`unresolved_references=null`、双回读 143/143 零差异 → Save As `fullpage-stateful-text.ebxprj`（`91a8fdda…23cc`）→ 关闭重开双回读 143/143，5 个文字对象的 text 数组逐项核对一致 → 截图确认三徽章“已待机”灰点正确渲染。
- **工具链**：`tools/ebx_native_codegen.py` 0.2.8（`text_states`）；`tools/validate_screen_json.py` 校验 `text_states`；回归 104/104 + 19/19 PASS（4 项实时 Schema 测试在无本机快照时跳过）。
- **Skill 同步**：`SKILL.md` 新增 Phase 8 多状态迁移；`native-screen-view.md` §3a 状态数组能力矩阵；`screen-spec.md` 状态字段契约；`visual-reconstruction.md` 多状态流程；新增 `scripts/setup_strings.py`；项目级与用户级副本同步，`dist/convert-ebpro-to-ebx.zip` 重打包（SHA-256 `57302910…4ce33a`，QUICK_VALIDATE PASS）。
- **判定**：状态维度 **PASS**；整页仍为视觉重建 PARTIAL；纯文本 `TextInput` 无法带状态（comment 留痕）；EBX 无按状态整页预览。详见 CMTP-055。
