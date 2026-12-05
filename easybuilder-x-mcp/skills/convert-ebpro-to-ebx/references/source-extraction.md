# CMTP/EMTP 源侧提取

## 1. 文件角色

- `.emtp`：EasyBuilder Pro 可编辑工程。
- `.cmtp`：cMT/cMT X EasyBuilder Pro 可编辑工程。
- `.cxob`：cMT/cMT X 编译、运行时或下载包。
- `.exob`：其他系列编译、运行时或下载包。
- `.ebxprj`：EasyBuilder X 可编辑工程。
- `.ebxobj`：gzip/tar 运行时包，不是本任务的最终可编辑交付物。

源文件已经是可编辑 `.cmtp` 时，不需要先 decompile。EBX 官方 `文件 » 反编译` 处理 `.ebxobj → .ebxprj`，不是 `.cmtp/.emtp` 直接导入。

## 2. 证据等级

按以下顺序标注，不得把低等级证据写成源模型事实：

1. `官方文档已证实`
2. `历史项目实测`
3. `本轮项目实测`
4. `静态观察`
5. `报告静态观察`
6. `推断`
7. `未验证`

文档支持不等于本机运行成功；子 Agent 报告不等于主会话验收。

## 3. 可恢复依赖与不可恢复设计语义

| 通道 | 可恢复 | 不能证明 |
|---|---|---|
| Label / Address Tag / String 交换 | 对应依赖 | Screen 和 Object 模型 |
| Picture / Shape 库 | 资源文件 | 引用关系、状态帧、动画保真 |
| `.flbx` | EBPro/EBX 使用的资源容器 | 仅凭扩展名证明无损兼容 |
| `.mlb` | Macro Function Library | 普通 `.edm` 宏完整迁移 |
| `.edm` / `.ebm` | 宏源码或交换 | startup/periodic/interlock 元数据保真 |
| PDF / 截图 | 视觉基线 | 精确几何、绑定、事件、层级 |
| Object List / EasyWatch | 运行时监视与部分控制 | design-time 完整属性与事件 |
| Clipboard / Windows Tree / 内存扫描 | 局部名称、地址或位图线索 | 可重建的完整设计模型 |
| EBPro「检视」叠加层 | 可见 `元件 ID` 与 `元件地址` 的部分关联、导航文字 | 对象类型、几何、属性、事件、完整对象清单、真实绑定 |

EasyWatch 可改值并执行 Direct Active macro，不是只读导出器；EBX `元件列表` 是控件面板，也不是 design-object exporter。

## 4. 已探索但未建立完整模型输出的路线

- 源 `.cmtp` 是私有容器，不是 ZIP、SQLite、PE 或 ELF；静态不透明不等于加密。
- 未发现可信的完整 JSON、zlib、JPEG、PNG 或设计对象序列化边界。
- Window Copy / Save As 会重写文件，但字节差异本身不证明可解码结构。
- Clipboard 没有可识别的设计对象序列化。
- 大范围只读内存扫描找到名称和地址，没有找到机器可读几何模型。
- Windows Tree 未暴露左侧工程树；拖拽只改变平移/缩放并选择对象。
- 静态 SECS/GEM 配置文档不是 HMI 对象模型。
- 未建立可用 DDE、COM server、TYPELIB/MSFT、VBA、OCX 或 host design-object API。
- JavaScript Object SDK 是运行时接口，不是 host design API。
- 2026-12-02 实测 EBPro「检视」：关闭 `元件地址` 只留 `SW_x`，关闭 `元件 ID` 只留 `LW-xxx`，可读到 6 个关联标签；对象点击未暴露语义属性面板，文字标签未取得可区分额外标签。该路线只能生成 synthetic marker，不能生成 source-backed 对象模型。

这些结果限制在本项目已检查证据；不要外推为“所有版本都不可能”。

## 5. 中间模型

使用仓库 authoritative 契约：

- `coordination/schemas/cmtp-intermediate-1.0.schema.json`
- `tools/validate_cmtp_intermediate.py`
- `coordination/fixtures/cmtp-intermediate-1.0.sample.json`

顶层字段：

```text
schema, sample_only, project, devices, variables, strings,
resources, screens, windows, macros, templates, unsupported, coverage
```

语义规则：

- 全局 ID 唯一；Screen / Window 名唯一。
- `mapped / partial / unsupported` 显式；partial 与 mapped 需要 `target_type`。
- Variable、String、Resource、property、Screen、Macro、Template 引用可解析。
- `change_screen` 目标存在；`invoke_macro` 目标存在。
- Template member / method / event 与 Resource frame / state 有效。
- coverage 与实际状态一致。
- 越界几何只警告，不静默修正。
- unsupported object 必须有 unsupported item 与 `source_ref`。

样本 fixture 是合成的，仅证明 Schema 可运行，不证明真实源对象已提取。

## 6. 源侧放行条件

只有同时满足才可生成 source-backed Screen View JSON：

- 对象身份与类型来自源证据；
- 几何、属性、绑定、事件、动画状态可逐项追溯；
- 引用目标存在或明确列入 unsupported；
- 每个字段保留证据路径或 source_ref；
- coverage 不把未提取对象计为 mapped；
- 未恢复语义不猜测、不补画、不用视觉近似顶替。

若只有依赖交换证据，迁移依赖并将 Screen 模型标为 blocked。若对象数提取为 0，只能说明“未提取”，不能说明“源工程没有对象”。
