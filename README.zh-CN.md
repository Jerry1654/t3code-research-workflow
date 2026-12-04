<div align="center">

<img src="assets/logo.svg" width="96" alt="">

# t3code-research-workflow

**T3 Code 多模型科研工作流**

[![check](https://github.com/Jerry1654/t3code-research-workflow/actions/workflows/check.yml/badge.svg)](https://github.com/Jerry1654/t3code-research-workflow/actions/workflows/check.yml)
[![license](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)
![prompts](https://img.shields.io/badge/prompts-%E4%B8%AD%E6%96%87%20%C2%B7%20English-4C8DF6)
![T3 Code](https://img.shields.io/badge/T3%20Code-v0.1.14%20nightly-D97757)

[English](README.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md)

</div>

一套在 [T3 Code](https://t3.codes) 里同时用三家模型做科研的提示词和搭建方法：一个模型担任总控和你对话，只有任务值得拆的时候，才把出主意、写代码、审查、浏览器操作和调研派给另外几个模型。

> [!NOTE]
> 这是一份实际在用的个人配置，原样公开，方便持续迭代，也方便别人照着复刻。它不是 T3 Code 的官方项目。

## 工作方式

和你对话的那个模型永远是**总控**。小事它自己答，核实和最终交付也归它。其余都是受派的子任务：交回给总控，不再往下派活。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture.zh-CN.dark.svg">
  <img src="assets/architecture.zh-CN.light.svg" alt="工作方式" width="100%">
</picture>

| 角色 | 模型和推理档位 | 做什么 | 绝不做 |
|---|---|---|---|
| **总控** | 和你对话的那个模型（这里是 Claude） | 定接口和验收标准、跑实验、核实、合并意见、提交、推送、交付 | 不核对就采信子任务的说法 |
| **独立顾问** | `gemini-4-carbon` high | 不看总控草稿，独立出第二份方案；逐句审改对外文字 | 改文件，编造数字或引用 |
| **实现** | `gpt-6.2-astra` xhigh | 按定死的接口实现大模块（不设工作树），写完用 scp 把改动文件传到总控机 | 跑实验、提交、推送 |
| **审查** | `gpt-6.2-sol` high / xhigh | 只读审查，最多两轮；只有固定清单里的几类问题能挡住结果 | 报风格偏好 |
| **浏览器与调研** | `gpt-6.2-sol` high | 多步浏览器流程和多来源调研，结论附来源 | 改项目文件 |

最要紧的是三条：

| 只派值得拆的活 | 第二意见是盲出的 | 纠正要变成检查 |
|---|---|---|
| 普通问题和小改动留给总控。 | 顾问拿到的是用户原话，不是总控的草稿；总控同时自己独立出一份，再把两份合并。 | 一个错被纠正时，同一次提交里加上脚本或测试，把这一类错全部拦住；写成文字规则是最后的办法。 |

## 仓库里有什么

```
prompts/
  zh/   源头，也就是实际在用的文件
  en/   英文翻译，由检查脚本保证结构与中文一致
    LEAD.md            总控规则
    lead-workflow.md   各角色的 delegate_task 参数
    CARBON.md          独立顾问规则
    GPT.md             实现、审查、浏览器与调研规则
    entry/CLAUDE.md    Claude Code 的全局指令文件   （总控机）
    entry/AGENTS.md    Codex 的全局指令文件         （协作机）
    entry/GEMINI.md    Antigravity 的全局指令文件   （协作机）
scripts/t3rules.py     检查、渲染、比对提示词
config.example.env     三个因机器而异的值
assets/                README 用图，由 scripts/make_figures.py 生成
```

三个入口文件只是很短的分流器：各自告诉模型先判断自己是总控还是受派子任务，再去读哪份规则。其余内容都在规则文件里，每个会话只读自己角色的那一份。

三个因机器而异的值在提示词里写成占位符，渲染时从 `local.env` 填入：协作机的主机名（`{{WORKER_HOST}}`）、协作机的用户主目录（`{{WORKER_HOME}}`）、总控机的地址（`{{LEAD_IP}}`）。

## 搭建

需要两台机器都装好 T3 Code（这里是 Linux 总控机和 Windows 协作机）、总控机上有 Python 3.9 或更高版本、协作机能通过 SSH 连到总控机，以及你要用的几家模型的账号。下面的步骤复现双机布局；单机见[改成你自己的](#改成你自己的)。

1. **在两台机器上把 T3 Code 起成后台服务**，并让它能从局域网访问：

   ```sh
   t3 up --lan
   ```

2. **安装并登录各家的客户端：** 总控机上是 Claude Code，协作机上是 Codex 和 Antigravity。然后在 T3 Code 的 provider 设置里把它们各自启用。

3. **把协作机关联到总控机。** 在总控机打开 *Settings → Labs → Linked environments*。在协作机运行 `t3 pair` 拿到配对码（默认五分钟后失效），然后在总控机执行下面的命令，其中 `<协作机地址>` 是协作机上 T3 Code 在局域网里应答的地址：

   ```sh
   t3 environment link <协作机地址> --pairing-code <配对码> --access full-access
   t3 environment list        # 协作机应当列出且可达
   ```

4. **让协作机能把文件传到总控机。** 把协作机的 SSH 公钥加进总控机的 `~/.ssh/authorized_keys`，并从协作机向你将要填进 `LEAD_IP` 的那个地址试传一次 `scp`，把主机指纹确认和免密登录都先过掉。

5. **在总控机上、在本仓库的克隆目录里渲染提示词：**

   ```sh
   cp config.example.env local.env      # 然后编辑 local.env
   python3 scripts/t3rules.py render --lang zh     # 或 --lang en
   ```

   会生成 `build/lead/` 和 `build/worker/`，目录结构分别相对于那台机器的用户主目录。

6. **安装。** 把 `build/lead/.t3` 里的内容拷进总控机的 `~/.t3`，把 `build/worker/.t3` 里的内容拷进协作机用户主目录下的 `.t3`。再装三个入口文件：`build/lead/.claude/CLAUDE.md` 放到总控机的 `~/.claude/CLAUDE.md`，`build/worker/.codex/AGENTS.md` 和 `build/worker/.gemini/GEMINI.md` 放到协作机用户主目录下的同名路径。它们是全局指令文件：如果已经存在，把渲染出的内容追加进去，不要直接覆盖。

7. **试一下。** 在总控机开一个 Claude 对话，让它验证到协作机的连接并原样带回回复。再让它做一个有实质取舍的方案（比如实验设计），确认协作机上出现了顾问的对话。

## 迭代

仓库是源头，装到机器上的文件是构建产物。

```sh
# 1. 改 prompts/zh/...，并在 prompts/en/... 里做同样的修改
python3 scripts/t3rules.py check         # 隐私扫描、占位符、中英一致、README 一致
python3 scripts/t3rules.py diff-lead     # 本机主目录里会变什么
python3 scripts/t3rules.py render --lang zh   # 或 --lang en；然后按第 6 步把 build/ 拷到位
```

以下情况 `check` 会失败：将要公开的文件里出现内网 IP、用户主目录路径、Windows 默认主机名、邮箱或形似令牌的字符串；某份提示词只有一种语言；两种语言在标题、条目数、表格行数、占位符或代码标识符上不一致；各语种 README 没有互相链接，或章节数不一致。每次推送时 CI 跑的是同一条命令。`assets/` 里的图和 `scripts/make_figures.py` 生成的不一致时也会失败。

## 改成你自己的

- **单机。** 如果几家模型都在同一台机器上，把 `LEAD.md`、`lead-workflow.md` 和 `GPT.md` 里关于 `environmentId` 的要求和“跨机器交付”的说法删掉，并给实现角色设 `isolation: "worktree"`，让它的改动留在独立检出里，等总控核实后再合入。
- **换模型。** 模型 id 和推理档位写在 `LEAD.md` 和 `lead-workflow.md` 的角色表里。在 T3 Code 的对话里让模型调用 `orchestrator_capabilities` 工具，按它报告的实际情况替换。顾问要和总控用不同家的模型。
- **换研究领域。** `LEAD.md` 的“数据与实验”和“审查”两节，以及 `GPT.md` 里的挡住项清单，是按机器学习论文写的：种子、消融、公开基准、冻结权重。换成你自己工作里不能破的约束，其余保留。
- **语气和语言。** `LEAD.md` 第一节规定对话语言和语气，属于个人偏好，随意改。

## 设计取舍

- **规则只写做什么，不写为什么。** 经过、日期和原因不进规则文件，这样每份规则才短到它的角色每次开工时都能读完全文。
- **总控核实，子任务汇报。** 拿到任务 id 不等于成功，读到完整回信不等于已经核实。实验、提交、推送只归总控。
- **不可用就是阻塞。** 模型或工具缺失时，总控如实报告，不悄悄换成别的模型。
- **审查有边界。** 最多两轮，只有固定清单里的几类问题能挡住结果，其余都只是建议。
- **先问清单，而不是处处小心。** 删数据、花钱、对外发送、改全局配置之前总控先问，其余直接做。

## 背景与致谢

这套工作流的灵感来自**卡兹克**在小红书上的分享，在此致谢。因为嫌麻烦，我没有从零手搓 Agent；之前也试过用单个 Agent 同时接入三家模型，但总会在兼容性上遇到各种磕绊。

后来转向 [T3 Code](https://t3.codes)，很大程度上是因为它现在对 Antigravity 的适配已经很顺手，配合 Cockpit Tools 也能很好地接入使用。再加上 T3 Code 本身功能很强，不仅支持多机器 Agent 协作和手机端直连，界面也是我很喜欢的 Codex 风格，所有组件信息都可以按需自定义。

把总控单独放在一台机器上，主要是因为那台是我的实验机，我在上面用严格的环境隔离把 Claude 约束了起来；日常本机没有那么严苛的环境要求，轻量任务可以直接在本机跑。大家也可以按自己的需求，自由定制适合自己的多 Agent 协作方式。

后续打算进一步研究 `autoresearch` harness 框架。

## 许可

[MIT](LICENSE)。文中的模型名、工具名和 T3 Code 的行为，是 2026 年 12 月在 T3 Code v0.1.14 nightly 版本上观察到的，今后会变。
