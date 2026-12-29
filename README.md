# 项目开发与验收 · Project Flow

v0.1.1 · 面向 DeepSeek Harness 的中文项目级 Skill。每次开发交付一个用户可以实际操作、失败时可以复现的结果。方法文件可独立使用，不依赖上游插件或 GitHub 工单服务。

## 开始一次开发

在本仓库的根目录打开 DeepSeek Harness，或把技能装入目标工程后从其 Git 根目录打开。先检查技能目录中是否出现 project-flow。若客户端未发现技能，可显式让它读取 [.dsh/skills/project-flow/SKILL.md](.dsh/skills/project-flow/SKILL.md)。

> 使用 project-flow。先核对当前项目的原始需求、验收计划和现有代码。完成最小可演示功能，从实际界面操作到数据库回读。写明版本、实际结果、证据与未测项。不得发布客户数据。

一个例子是“库存询价”。同品种在库 230 株、预占 40 株、客户要 200 株，必须显示可供 190 株、缺 10 株，且报价不能改变库存。从这条路径再扩展到订单、扣库和出圃。详见[三个场景](examples/scenarios.md)。

## 日常方法

| 阶段 | 对照上游 | 我们采用的做法 | 何时进入下一步 |
| --- | --- | --- | --- |
| 明确需求 | Matt 的 grill-with-docs、to-spec | 核对原始要求，写清角色与术语 | 关键歧义已解决，范围和排除项明确 |
| 验证风险 | pstack 的 architect、Matt 的 prototype | 先验证最不确定的接口和环境 | 有原型证据或已说明阻塞 |
| 拆任务 | Matt 的 to-tickets | 一张卡贯通界面、接口、规则和数据 | 依赖、失败场景和验收方法齐全 |
| 实现 | Matt 的 tdd、implement | 一次一个行为，先看测试失败再实现 | 通过目标测试且没有引入回归 |
| 审核 | Matt 的 code-review、pstack 的 unslop | 先逐项对应需求，再检查实现和历史包袱 | 问题已解决或记录风险 |
| 验收与迭代 | pstack 的 create-verification-skill | 用真实入口核对业务结果 | 记录版本、证据、限制和回退方式 |

产品负责人确定范围。实现者按卡交付。复核者只拿原始规格、版本及必要的脱敏数据，先独立记录结论，再看实现者的结果。没有独立复核时如实标记。默认不启用多智能体，不依赖具体客户端的自动调度。

使用[工作模板](.dsh/skills/project-flow/templates.md)记录决策、任务和证据。小改动直接复用现有文件。固定需求映射到测试，只有已验证的事实才能写入结果。

## 安装与隔离

要求 Python 3.10+、Git。以仓库为当前目录，Windows 示例使用 PowerShell。脚本仅新增缺失的项目级技能。如果本地版本不同会停止，不覆盖用户修改。

```powershell
python tools/flow.py install "D:\Projects\MyApp"
python tools/flow.py upstream
python -m unittest discover -s tests -v
```

第一条安装自研的 project-flow，目标应是实际 Git 根目录。第二条单独从 GitHub 克隆两个上游最新提交，首次需要联网。在 .local/matt 和 .local/pstack 两个独立目录下保留原仓库 source、选定技能的 .dsh/skills 目录、提交号及来源清单 source-lock.json。二次运行核验已有版本，不自动追踪 main。可单独指定 upstream matt 或 upstream pstack。离线包不包含上游仓库。

如需在同一父目录的三个项目上操作，可在 PowerShell 使用下方命令。它只选择包含 01_原始需求.md 的三个直接子目录。若目录数量不符，使用上面的单项目命令。

```powershell
.\tools\setup.ps1 -ProjectsRoot "D:\Projects\Graduation"
```

上游两套工具按需参考，避免同时加载同名指令。插件宿主、子代理、命令别名和工单平台各不相同。脚本只安装选定的技能目录，不运行上游脚本、不配置 Cursor 模型规则、不保证原生指令在 DSH 等效。跨目录引用应回查 source。使用前审阅上游差异，在干净工作区试跑。仓库自带的统一入口已把核心方法写成独立流程。

## 参与贡献

建议从一个能重现的问题开始。例如，重复确认同一笔发货会不会扣两次库存？提交 Issue 时使用虚构输入，写清触发步骤、期望结果和实际结果。若改动安装工具，请同时补充能暴露该问题的回归测试。

1. 从自己的 Fork 建分支，聚焦一个问题。
2. 运行 `python -m unittest discover -s tests -v`，说明哪些验证尚未执行。
3. 核查 `git diff --cached`。请勿提交客户信息、真实单据、任务书、数据库、凭据和上游镜像。
4. 提交 Pull Request，附上最小复现、验证结果与回退方式。使用工具生成的修改也应由提交人复核。

## 版本维护

参阅[版本记录](CHANGELOG.md)和[来源说明](SOURCES.md)。升级业务项目时先比较本地差异，备份旧目录再安装。回滚时恢复备份。上游新增模块后，如已有隔离目录，请另建干净工作区重新获取，对比 source-lock.json 与上游变更后再采用。
