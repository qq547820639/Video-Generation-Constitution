# 更新日志

记录《视频生成宪法》的版本演进。每条包含：改动内容、思想来源、决策理由。

---

## 2026-09-05 · v2.1 · 补齐四个对外接口：从导演手册升级为团队操作系统

### 触发来源

以视频生成团队流水线架构（采集→策划→制作→质检→交付，角色间靠结构化产物传递）为参照系审计 V2.0，结论：V2.0 是优秀的**单角色内部方法论**，但没有任何"对外接口"——产物止步于人眼与视频模型，无下游消费、无回流入口。按影响×收益排序出 P0×4 / P1×3 / P2×2 缺口，本轮全量实施。

### 接口落点

| 缺口 | 优先级 | V2.1 落点 |
| --- | --- | --- |
| 机器可读产物契约 | P0-1 | `schema/constitution-package.schema.json`（19 顶层属性的 JSON Schema draft-07：commercial/task/state/phrases/causal_chains/camera/audio/budget/risk_register/final_prompts/quality_gate/iteration_log…）；PART I 新增 O 节挂载 |
| 生成后验收闭环 | P0-2 | `references/post-generation-protocol.md`：T0-T4 测试分级判据、实测评分卡（逐项附证据时间点）、9 步失败归因树、Do-Not-Change 冻结清单；PART H.3 挂载 |
| 模型能力探测层 | P0-3 | `references/capability-matrix.md`：五问探测清单 + 起点参考矩阵 + 探测结果处理规则；PART G.1 挂载 |
| 失败经验沉淀机制 | P0-4 | `references/failure-cases.md`：条目模板、12 条种子案例（自方法论已知崩坏提炼）、沉淀与升级流程（同类根因≥3 条触发宪法规则升级） |
| 素材采集/准入层 | P1-5 | `references/production-integration.md` §一：参考图准入六项检查，结果回填制作包 |
| 团队角色接入点 | P1-6 | 同上 §三：宪法 ×（主理人/策划/提示词工程/渲染/复盘）五角色挂载矩阵；制作包为唯一交接物 |
| 多段拼接一致性 | P1-7 | 同上 §二：低复杂度点切开原则、状态交接逐字对齐、T4 拼接验收 |
| 生成次数预算 | P2-8 | post-generation-protocol §四：测试片段≤5 / 主迭代≤6 轮 / 单轮重生成≤3 次，超限上报不默认烧配额 |
| 自动化 lint | P2-9 | `tools/lint_prompt.py`：10 条机器规则（时间切片/负面密度/抽象目标/动作列表/三重满载/双语/护栏洪水/终止状态/BPM-only/商业留白），已用问题样本（2 fail/6 warn/1 info，exit=1）与合格样本（0 误报，exit=0）实测；PART K 门 2 挂载 |

### 设计决策

1. **主文件只加挂载点不膨胀**：system-prompt.md 仅增 5 处共约 15 行（G.1 探测前置 / H.3 验收回流 / K 门 2 lint 挂载 / I 新增 O 节 / 扩展模块清单），接口细节全部进 references——延续 v2.0 抗通胀纪律。
2. **能力矩阵写成"探测动作"而非静态事实**：模型迭代频繁，矩阵数值标注"起点参考，以官方文档为准"，方法论核心是每次任务前的五问逐项确认，保证数据过时后流程仍成立。
3. **验收判据全部要求"可打勾"**：写不出打勾条件的测试目标先按 B.1 宪法化改写再开测——验收协议自身遵守宪法第一原则。
4. **lint 工具零依赖**：仅用 Python 标准库（re/json/argparse/unicodedata），保证任何环境可直接运行；规则与宪法条款一一映射，机器检查不替代 PART K 门 2/门 3 的人工自查。
5. **失败案例库含升级机制**：不只沉淀，同类根因累计≥3 条时反向触发宪法规则修订——闭环到方法论本身。

### 版本口径

- v1.0 = 生成控制系统（docx 44 章正本）
- v2.0 = 全链路操作系统（五层架构）
- v2.1 = 团队操作系统（四个对外接口 + 自进化机制）

---

## 2026-09-05 · v2.0 · 整体重构：从生成控制系统升级为全链路视频生成操作系统

### 触发来源

两份外部方法论附件的融合重构：

1. **AI 电影级短视频工业化生成系统 V4.0.1**（ai-video-industrial-gen）——商业定位、反虚构纪律、事件驱动语法、平台适配
2. **导演型写作系统 V3**（director-writer）——控制理念（立意层）、受众判断、模式路由、句子级事实纪律、三层验证

### 重构前的结构性缺口（v1.0 审计结论）

v1.0 是一套优秀的 **L0-L2 生成控制系统**（状态模型、风险方程、因果动作链、条件预算、诊断树），但存在四个结构性缺口：

1. **无上游**：不回答"这条视频为什么拍、给谁看、达成什么商业目的"。PART 1"先定义成功"只解决可验收性，不解决立意方向。
2. **无商业层**：无渠道/意图解析、无模板化美学、无留白规范、无双语输出、平台语法仅覆盖 H3。
3. **流程单一**：只有"生成 + 诊断"两种姿势，缺版本拆解（多平台/多时长/多受众）与执行转化（分镜表/生成清单/后期备注），也无"先确认再动笔"的分层交付纪律。
4. **无事实纪律**：对提示词中的口播/字幕/卖点描述没有反虚构与来源要求。

### 架构变更

v1.0 三层（L0 宪法原则 / L1 任务模块 / L2 模型语法）扩展为五层：

```
L-1 立意与商业层（新增）
L0  宪法级原则（保留）
L1  任务模块（扩展：场景修正案 × 四大商业模板，正交融合）
L2  模型语法（扩展：H3 + Sora/Runway/可灵/即梦/海螺 + 双语纪律）
L3  工程流程（新增：五模式路由、三层验证、三段质量门、迭代纪律）
```

### 新旧思想映射表

| 新思想 | 来源 | V2.0 落点 |
| --- | --- | --- |
| 控制理念（Controlling Idea）三级水平、反命题测试、绝不出现在片中 | director-writer §立意层 | PART A.1 + references/narrative-and-diagnosis.md §一 |
| 六项前置判断、受众决定语调 | director-writer §核心判断 | PART A.0 / A.2 |
| 四种工作模式 + 自动判断入口 | director-writer | PART H（扩展为五种，新增"立意策划"） |
| 句子级事实严谨度（来源/类比/极值三测试） | director-writer v3 | PART A.3 + references §五 |
| 三层验证（立意稿 → 结构稿 → 完整稿） | director-writer §成稿三层 | PART H.2 |
| 母稿拆版（按立场逻辑拆，不按字数删） | director-writer §拆版 | 工作模式④ + references §三 |
| 执行转化（分镜表/采访提纲/后期对应） | director-writer §执行 | 工作模式⑤ + references §四 |
| 四大商业模板（A 高奢出海 / B 视觉种草 / C 剧情带货 / D 工业 B2B） | ai-video-industrial-gen §Step 2 | PART B.3 + references/commercial-templates.md |
| 反虚构铁律、`[补全推断]` 标注、版权前置 | ai-video-industrial-gen §〇 | PART A.3 |
| 信息降级阶梯 L1-L4、禁止无谓反问 | ai-video-industrial-gen §Step 1 | PART A.4（保留 v1.0 关键信息澄清例外） |
| 冲突裁决（渠道商业目标 > 观众体验 > 风格美学 > 字面措辞） | ai-video-industrial-gen §1.3 | PART A.5 |
| 事件驱动镜头语法（Event 1-4，禁止"第X秒"切片） | ai-video-industrial-gen §Step 3 | PART D.1（与 v1.0 Visual Phrase 融合：商业四事件轴 + 叙事六角色） |
| 标准化输出结构、商业设定快照、后期投放备注 | ai-video-industrial-gen §Step 4 | PART I（A 节新增快照，N 节新增后期备注） |
| 双语输出（中文可灵/即梦/海螺 + 英文 Sora/Runway） | ai-video-industrial-gen 运行约束 | PART G.2 / I.K |
| 平台语法差异表 | ai-video-industrial-gen references | PART G.4 + references/platform-syntax.md |
| 交付前质量门（10 项自检） | ai-video-industrial-gen | PART K 门 1（适配为 8 项硬检查，与 v1.0 条件竞争检查、100 分评分融合为三段门） |
| 绝对写实（皮肤微观纹理反塑料感） | ai-video-industrial-gen 运行约束 | references/commercial-templates.md §绝对写实默认值（限定人物类任务） |
| 商业留白（Logo/字幕/贴条安全区） | ai-video-industrial-gen 运行约束 | PART I.K + references §商业留白规范 |
| Hero Prop 单主推原则 | ai-video-industrial-gen §1.2 | PART A.5 |
| 演进日志纪律 | director-writer _changelog.md | 本文件（CHANGELOG.md） |

### 保留决策（v1.0 核心资产，一字未降级）

- 状态模型五分类、质量方程与失败风险方程
- Viewer Attention Map、时序注意力调度、P0-P3 仲裁、Prompt Budget
- 因果动作链六环节（State → Force → Propagation → Transition → New State → Inheritance）
- 运动架构优先于动作数量、主/次级运动、生物力学、恢复段
- 摄影机本体论、场景锚点 3-7 原则、光照空间来源、Beat-Action Mapping、表演状态机
- 参考图四类任务路径设计、Reference Priority Map
- H3 完整映射（含对白规则）
- 诊断树、版本迭代纪律（1-3 变量）、100 分验收体系
- **十二条不可违反的底线**：保持原 12 条与顺序不动（品牌资产），新增内容以"立意与商业层铁律 3 条"并列呈现，不入正文

### 文件结构变更

```
v1.0                                v2.0
├── README.md                      ├── README.md（重写）
├── system-prompt.md（30 PART 平铺）  ├── system-prompt.md（A-M 分层重构）
└── 视频生成宪法_v1.0.docx           ├── references/
│                                     ├── commercial-templates.md（新增）
│                                     ├── platform-syntax.md（新增）
│                                     └── narrative-and-diagnosis.md（新增）
│                                  ├── CHANGELOG.md（新增）
│                                  └── 视频生成宪法_v1.0.docx（保留为生成层方法论存档）
```

### 关键工程决策记录

1. **docx 不重写**：44 章正本作为 v1.0 生成层方法论存档保留；V2.0 增量以 markdown 活系统演进。理由：docx 是静态存档，markdown 是可迭代主体；重写 docx 的边际收益低于维护两套正本的风险。
2. **system-prompt.md 保持自包含**：核心方法全内联，references 为可选深度注入。理由：主要使用场景是"复制进 ChatGPT/Claude"，用户可能没有仓库文件；自包含保证 80% 效果，注入后 100%。
3. **模板与修正案正交而非合并**：模板管"长什么样、为什么拍"（美学/商业），修正案管"怎么不崩"（物理/状态）。冲突时修正案优先——美学再对，崩了全错。
4. **澄清例外保留**：ai-video-industrial-gen 的"禁止反问"在视频域不完全成立——参考帧关系、时长、身份定义错误会导致全盘返工，故 L1-L4 阶梯保留四类强制澄清例外。
5. **事件轴与 Visual Phrase 融合而非并列**：两者同构（都是"单主任务时间段"），统一为"事件驱动 Phrase"，商业类默认四事件轴、叙事类六角色，避免用户面对两套分段体系。

### 规模控制

- system-prompt.md：v1.0 约 1893 行 → v2.0 约 900 行（去除空行冗余与重复示例，融合后净信息密度提升；references 分流扩展规格）
- 吸取 director-writer changelog 的"抗通胀"教训：主文件不无限膨胀，增量进 references

---

## 2026-08 · v1.0 · 初版

- 44 章正本（九编 + 附录）：《视频生成宪法_Video_Generation_Constitution_v1.0.docx》
- system-prompt.md：30 PART 通用总控母提示词
- 核心体系：状态模型 / 质量与风险方程 / 时序注意力调度 / 条件仲裁与预算 / 因果动作链 / 摄影空间光照声画表演 / 参考帧路径 / H3 映射 / 诊断与迭代 / 100 分验收 / 十二条底线
