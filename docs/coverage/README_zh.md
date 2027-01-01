# 多维任务分类与覆盖分析

[English guide](README.md) · [统计结果](RESULTS.md) · [题目与版本](roster.csv) · [逐题标注](profiles.csv) · [标签定义](vocabulary.json)

这套工具帮助出题者查找相近题目，判断新题可能补充哪些场景。领域、能力、模态仍以题包原值为准。新增标签独立保存，投稿无需新增字段，评审分配、收录规则和判分保持原样。

## 快速使用

在仓库根目录用 Python 3.11 或更高版本运行。只用标准库，无需媒体、模型、账户或网络。

```sh
python3 scripts/task_coverage.py --scope all --format html > coverage.html
python3 scripts/task_coverage.py --scope ready --where primary=match --axes domain
python3 scripts/task_coverage.py --axes primary,answer --format json
python3 scripts/task_coverage.py --tasks tasks
```

浏览器打开 `coverage.html`，选范围、行列和筛选条件，点数字查看具体题目。在列表内按题目 ID、中文简述或 PR 编号搜索，展开可看全部标签。只有点击外部来源链接才需要联网。`--scope all` 生成可以切换范围的页面，其他范围生成单独页面。

Markdown 和 JSON 可以用 `--axes` 选择一至三个不同维度，默认统计正式版的 `domain,capability,modality`。重复使用 `--where` 取交集。带空格的值用引号包住，例如 `--where 'capability=II. Hyper-Capacity'`。可用 `--where reference=unknown` 专门查待核实记录。

## 先看统计范围

[2027 年 1 月 1 日快照](RESULTS.md)按题目 ID 去重。只有 **release** 代表已发布的评测集。其余范围有重叠，不能直接相加。

| 范围 | 题数 | 来源 |
| --- | ---: | --- |
| `release` | 122 | main 上与 v0.1 冻结清单一致的题目 |
| `stage` | 131 | v0.2-candidates 分支，93 题也在正式版中 |
| `added` | 38 | 仅暂存分支有的题目 |
| `ready` / `draft` | 182 / 20 | 开放的新题 PR，按非草稿及草稿分开 |
| `open` | 202 | 此次纳入的全部开放新题 PR |
| `new-task` / `v0.2-candidate` | 181 / 5 | 非草稿中带相应标签的子集 |
| `union` | 342 | 正式版、暂存版和开放非草稿去重合计 |
| `all` | 362 | 在上项基础上计入草稿 |

选取带 `new-task` 标签或标题以 `[Task]` 开头的开放 PR（忽略大小写），核对单个任务目录，在记录的提交版本读取题包。其中 #678 没有前述标签。标题和标签都缺失的投稿可能漏计。非草稿也可能处于暂缓状态，标签和状态只反映采集当时的情况。

[题目清单](roster.csv)保存来源、PR 编号及提交、两种相关标签、官方三项分类和配置视频时长。正式版与暂存版的提交链接见[统计结果](RESULTS.md)。标记为 `both` 的题在两个版本的官方三项分类一致。合看时以正式版为准，单看暂存版时用暂存提交和 `stage_seconds`。两版共用初步标注，个别题面如有变化请对照原文。同一素材或解题方法也可能出现在不同 ID 中。

## 每题怎样归类

OpenAI Codex 根据任务描述、题面、声明的评分规则和能查到的公开真值说明做了首轮标注，尚未测量独立人工标注的一致性。中文简述便于检索。所有补充标签都可以按原文复核。

| 维度 | 核对的问题 |
| --- | --- |
| `domain`、`capability`、`modality` | 官方题包声明的领域、视觉能力、输入模态是什么？取值沿用 [check_stats.py](../../scripts/check_stats.py)。 |
| `primary` | 最终要交付什么结果？十类工作中选一项。 |
| `work` | 涉及哪些工作？包括主项和已标出的辅助项。 |
| `subject` | 应用在哪些具体场景？ |
| `observation` | 给了哪些观测资料？例如显微图、深度图、声音。 |
| `challenge` | 难点在遮挡、低对比度还是其他条件？ |
| `reasoning` | 可能用到哪些推理？例如几何关系、保持目标身份。 |
| `space`、`time` | 要辨认多大尺度的对象？是否依赖时序或多次观测？ |
| `interaction` | 信息给定、可申请新观测，还是行动会改变后续观测？ |
| `reference` | 从已查材料能确定哪些真值来源？ |
| `answer` | 评分规则允许怎样的答案？ |

[标签字典](vocabulary.json)列出全部取值。主项包括识别诊断、转录译码、定位分区、计量估参、匹配配准、追踪与过程复原、空间与结构重建、未来预测、方案选择与优化、判断可确定范围。两视角配准后求距离时，主项是计量 `measure`，辅助项是匹配 `match`。恢复过去轨迹用 `track`，推断观测结束之后的结果用 `forecast`。只有题目直接问哪些结论可确定、有哪些相容解释等才标记 `identify_bounds`。只给数值容差不算。固定资料下的方案选择可以同时是 `decide` 与 `fixed`。

真值来源和评分方法分开看。专家标注可以精确匹配，也可以容许位置误差。任意等价答案均可得分用 `alternatives`，要求列全用 `set`。一题可以采用多种判分规则。本分析没有重新证明 GT 正确性、唯一性或模型实际推理过程。

## 如何查真值来源

[逐题依据与链接](RESULTS.md#reference-audit) · [首轮标注](https://github.com/cdb342/vision-last-exam/blob/d528b8a561dda9b3d1ccdd216c59d84dc7fea9af/docs/coverage/profiles.csv)

362 题现已全部复核。第一批是初筛未确定来源的 90 题，第二批是已有来源标签的 272 题。逐题对照快照版本的题包、评分规则、作者记录和可取得的上游材料。正式版与暂存版共有的题仍按正式版取证。作者记录的直接观察也可以有据，核到来源不保证已经独立复现、专家签字、唯一可解或获官方接收。

| 批次 | 题数 | 来源有据 | 部分有据 | 来源未明 |
| --- | ---: | ---: | ---: | ---: |
| [第一批](reference_audit.csv) | 90 | 42 | 24 | 24 |
| [第二批](reference_followup.csv) | 272 | 238 | 24 | 10 |
| **去重总计** | **362** | **280** | **48** | **34** |

第一批为 66 题补充了来源。对照[第一批完成时的版本](https://github.com/cdb342/vision-last-exam/blob/32d090f6d49b27d196feaa742b42c5d3fc3e5e7d/docs/coverage/profiles.csv)，第二批有 107 题补充来源类型，23 题更换或删减类型，10 题退回 `unknown`，132 题保留原分类。分类表只改 `reference` 字段。两批均保留逐题依据，每题至少有一条指向固定提交的题内链接。

按决定答案的证据选标签。例如标定位置再求距离可同时标为仪器量测与规则推导。真实地形上的虚拟相机位姿可以完全由渲染程序设定。同一份转写的两种导出仍属同一份标注。题目有捷径、难度不足或被移出候选，与来源能否查明分开记录。

| 状态 | 题数 | 判断标准 |
| --- | ---: | --- |
| `documented` | 280 | 有材料说明来源与判分目标的关系。各题复算程度见对应记录。 |
| `partial` | 48 | 部分字段或来源类型有依据。缺少的映射、争议假设等已逐题写明，仅标出能确认的部分。 |
| `unresolved` | 34 | 只能查到录制素材、答案文件或标准解等，仍无法确认标注方法。来源保留为 `unknown`。 |

在交互页面用 **Audit batch** 选择批次，用 **Reference audit** 选择证据状态，展开每道题的来源行。以下命令可以分别查看全部复核记录、部分有依据的题、来源未确定的题。使用复核筛选时，JSON 同时提供逐题说明和链接。缺省范围仍是正式版。

```sh
python3 scripts/task_coverage.py --scope all --review audited --axes reference --format json
python3 scripts/task_coverage.py --scope all --batch followup --review partial --axes primary
python3 scripts/task_coverage.py --scope all --review unresolved --axes domain
```

常规来源统计会计入部分有依据的标签。在全部范围内筛选 `documented` 可单看 280 题，添加 `--batch initial` 或 `--batch followup` 可限定核查批次。复核筛选只适用于此次快照，不能和本地题包或增量试算混用。

**几种可复查的核对方法**

- 两份英法讲话和一份中文新闻稿分别与评分文本做 NFC 规范化，折叠大小写，只保留字母和数字。检查整段是否在原文中连续出现。文字吻合仍无法断定作者采用了哪种转写方法。
- 定位题用原文件名查询 Wikimedia Commons 页面坐标，逐张比较经纬度。爆炸测距用声画起点之差乘题设声速，水跃用给出的弗劳德数和题面公式复算。
- T-LESS 料箱题按场景、帧号读取 `tless_test_primesense_all.zip` 中的 `scene_gt.json`，按物体编号统计全部实例，再用 `raw_to_part` 换成题包编号。每个视角分别对照同一料箱，不能把三个视角的数量相加。
- 阿拉伯语索引按顺序读取两份固定版本 RASAM PAGE XML 的正文区，依题目规则逐一检查 28 个词与 70 行的包含关系。另以布局表核对拼接编号。历史书手题按作者 ID 把页面分组，按无序集合比对。
- 电路板题用图像尺寸、类别和排序后的缺陷框匹配验证集 JSON。24 个框唯一对应六条图像记录。心脏 MRI 以来源编号联结测试集 CSV，逐例核对十例类别、两个关键帧和两项射血分数，允许原表取整误差。
- 建筑损伤题按灾后图文件名和等级筛选 xBD 多边形。五幅图上的 12 个目标均有至少两处候选，仅凭等级无法确认具体建筑。
- 相机重访题对十组共 88 个位移向量分别求最小欧氏距离，核查范围限于题包保留的候选。滑块拼图从初盘按记录移动空位 34 步。两道心率题分别对 54 次和 30 次屏显读数分窗求均值并保留一位小数。
- 沸腾题按帧率换算，原片 180 帧约对应 3551 个传感器采样点。读取所链接的热学数组，分别对 `surface_temperature_C`、`thermocouple_1_C`、`heat_flux_W_cm2` 求滑动均值，保留两位小数。六组三列数值均有匹配窗口，起点不唯一。
- 刀具题先将清单中的 22 处论文标签映射到题设类别再比较。投篮题先按构建脚本的固定种子打乱六条人工标注，再对照题内编号。

工具离线运行。证据链接可能指向含有答案的评审材料，勿放入答题环境。修订来源时同时检查 [profiles.csv](profiles.csv) 和对应批次的核查表。证据路径以 `|` 分隔，题内相对路径使用实际复核的提交版本，外部链接使用 HTTPS。重新生成报告，核对[测试预期](../../scripts/test_task_coverage.py)。

## 如何看覆盖度

对每道题，把所选维度的标签逐一组合。同一题在每格最多贡献一次，但可出现在多个格中。组合只表示标签在同一题出现，未必对应同一个子问题。`primary` 和 `work` 二选一。

- **已知题数**指所选维度都有取值的题。未确定的题不填进任何格，JSON 的 `unknown_ids` 列出对应 ID。
- **理论格数**是所选维度的词表大小相乘。**已覆盖格**至少有一道题，**单题格**只有一道。JSON 仅列非空格，`empty` 给出空格数量。
- 有些组合不合理，或不在项目目标内。格子覆盖比例不能推算现实世界覆盖率。空格适合拿来提问，不能据此定配额、评难度、判重复或作录用决定。

### 加一题能补什么

```sh
python3 scripts/task_coverage.py --axes domain,primary --add ind-edge-forensics-001
python3 scripts/task_coverage.py --axes subject,primary,observation --add ind-edge-forensics-001
```

以正式版为基准，工业领域已有 4 题主要做分类识别。对刀具磨损题细看，“制造 × 识别 × 显微成像”从 0 题变成 1 题，“质检 × 识别 × 显微成像”从 1 题变成 2 题。同一题从不同角度能看到不同增量，是否有新意还要看题面与证据。

用 `--add` 指定快照中未纳入当前基准的 ID。尚未收录的题用 `--add-dir path/to/<task-id>`，可带 `--add-profile path/to/one-row.csv`。筛选条件同时约束基准和新题。缺失所选标签时增量未知，基准保持不变。

## 本地使用与维护

- `--tasks tasks` 仅读取本地 `*/task.toml`。如需标注，用 `--profiles path/to/profiles.csv` 提供本批题目的部分或全部记录。工具不会按 ID 自动套用旧版标注。缺失项保持未知。正式投稿仍用现有题包校验脚本。
- 复制[标注表头](profiles.csv)，以 UTF-8 保存，每题一行，ID 唯一。多标签用 `|` 分隔。`primary`、`interaction` 各一个值。`secondary` 可以为空，不能重复主项。未确定的维度单独填 `unknown`，简述可留空。
- `python3 scripts/task_coverage.py --report` 从仓库内两份 CSV 重建统计，无需读取实时 GitHub。纠正标注时在修改说明中附题面或评分依据，重新生成 [RESULTS.md](RESULTS.md) 并运行 `python3 scripts/test_task_coverage.py`。
- 更新调查时保留历史快照，重新记录两个分支和开放 PR 的提交，核对重名 ID、版本差异，说明抽样和词表变化。只有在范围、定义一致时才直接比较。重要判断建议另请一人独立标注样本，按原文解决分歧。
