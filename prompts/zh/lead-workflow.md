# T3 Code：按需并行协作

## 什么时候拆

**当前与用户直接对话的模型就是总控（lead）**，负责最后交付。能独立做完并核实的小任务直接做。只有以下情况才启动协作，并只派必要角色：

- **大方案独立第二意见**：存在实质取舍时，总控是 Claude 或 GPT 时异步派给 Carbon High；总控是任一 Gemini 模型时，派 Antigravity 里的 Claude Opus 5.5 High 担任只读顾问，只给用户原话和必要背景、不给草稿；同时主线程自己独立出一份，两边真正并行。
- **文字顾问**：论文正文、摘要、图注、回复信等成段对外文字，主线程先写一版，再派 Carbon High 审改（总控就是 Carbon 时改派 Antigravity 里的 Claude Opus 5.5 High；提供原稿、目标读者和对应底表证据）。
- **独立大模块实现**：输入、接口、可写范围和验收标准已定死且模块足够大，派 Astra xhigh（不设工作树，写完用 scp 传回本机指定目录）。几十行小改、修审查发现、要来回对数的代码留在主线程。
- **只读审查**：一个错误足以影响论文结论，或用户要求独立复核，派 Sol 只读审查。普通问题 high；数据划分、基准、评测统计、冻结权重和凭据配置用 xhigh。
- **浏览器与大调研**：多步/跨站浏览器流程、反复尝试的页面操作、多来源大调研，派 Sol high 异步完成；简单搜索和几步本地检查留在主线程。

受派子任务只交付任务，不递归派活。工具、指定模型或档位不可用时直接报告阻塞，不退回 CLI 起顶层线程，不静默替换模型。

## 怎样在 T3 并行派活（`delegate_task`）

本机（Ubuntu）只有 Claude；Antigravity 和 Codex 在关联机器 {{WORKER_HOST}} 上：先用 `t3_environment_links` 取它的 `environmentId`，核对能力和派活时都带上（`target.environmentId`，并用 `t3_project_list` 选那台上的 `projectId`）。

大方案并行时，先发 `delegate_task` 拿到 `taskId`，**立刻在同一轮自己动笔写主线程的方案**，写完再合并子任务结果。

### 角色与 `delegate_task` 参数对照

下表各角色都跑在 {{WORKER_HOST}} 上，所以 `task` 标记里的规则路径是那台机器的 Windows 路径。

| 角色 | `providerInstanceId` | `model` | `options` | `isolation` | `task` 开头固定标记 |
|---|---|---|---|---|---|
| 独立方案（总控为 Claude / GPT）、文字顾问 | `antigravity` | `gemini-4-carbon` | `{"thought_level": "high"}` | `shared` | `T3 委派 · gemini-4-carbon · 只读顾问。先读 {{WORKER_HOME}}\.t3\rules\CARBON.md。` |
| 独立方案（总控为 Gemini）、文字顾问（总控为 Carbon） | `antigravity` | `claude-opus-5-5` | `{"thought_level": "high"}` | `shared` | `T3 委派 · claude-opus-5-5 · 只读顾问。先读 {{WORKER_HOME}}\.t3\rules\CARBON.md。` |
| 独立实现（gpt-worker） | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "xhigh"}` | `shared` | `T3 委派 · Astra · 独立实现，跨机器交付。先读 {{WORKER_HOME}}\.t3\rules\GPT.md。` |
| 只读审查（gpt-review） | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "high"}` | `shared` | `T3 委派 · Sol · 只读审查。先读 {{WORKER_HOME}}\.t3\rules\GPT.md。` |
| 深度审查（gpt-review-deep） | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "xhigh"}` | `shared` | `T3 委派 · Sol · 深度只读审查。先读 {{WORKER_HOME}}\.t3\rules\GPT.md。` |
| 浏览器与大调研（gpt-browser） | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "high"}` | `shared` | `T3 委派 · Sol · 浏览器与大调研。先读 {{WORKER_HOME}}\.t3\rules\GPT.md。` |

派活时在 `task` 里写清目标、上下文、任务边界、是否只读、验收条件；只发任务必要材料。

## 各角色交什么

- **总控（lead）**：定接口和验收标准、合并有用意见、实际跑检查、读文件或底表；分歧按证据裁决。用户要求看某个模型的回复时原样转述，自己的说明另列。
- **独立顾问（Carbon / 替代只读顾问）**：只读；前提、建议、取舍、证据缺口说清楚。文字审阅列原句、改句、理由。没有材料支持的结论不补写。
- **实现（Astra）**：在任务指定的目录里沿用现有加载器和统计脚本，按定好的接口修改，改了哪几个文件就用 scp 把哪几个传到任务指定的本机目录。交回已传文件清单（本地路径和远程路径）、检查结果、未验证项，不提交推送，不在 Windows 端跑实验（实验都由总控在 Ubuntu 本机上跑）。
- **审查（Sol）**：只读；区分挡住结论的问题与建议，给出处、发生条件、复核方法。最多两轮，仍有实质分歧交用户决定。
- **浏览器与大调研（Sol）**：只读项目代码，允许联网与操控浏览器；交回结论、关键事实、来源链接、日期或截图路径。
