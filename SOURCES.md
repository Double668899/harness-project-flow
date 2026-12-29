# 设计依据与兼容范围

- [Matt Pocock · skills](https://github.com/mattpocock/skills) 和 [to-tickets](https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md) 提供术语澄清、规格、纵向拆分和测试节奏的参考。
- [Lauren Tan · pstack](https://github.com/cursor/plugins/tree/main/pstack) 和[设置说明](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/01-setup.md) 提供架构预审和实际入口验证的参考。
- [DeepSeek Harness 技能发现](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills) 说明项目级技能目录。不要将已发现技能与已成功执行所有外部指令混为一谈。

项目采用独立编写的中文规则，不打包上游源码。两套上游公开资料均标明 MIT。实际下载后以对应提交的许可证为准，保留原始版权与许可声明。需要分发原文件前重新核对许可。上游版本、目录和工具名称可能改变，发生歧义时安装器停止。

开发时的项目管理技能只供开发者使用。交付给业务用户的运行时技能必须另行设计和授权，禁止将开发者命令、账号或项目文件打进客户端。

## 本次核对的上游版本

- [Matt Pocock · 558baad](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581)。选取 7 个主要模块，并加入 grilling、domain-modeling、codebase-design。
- [Cursor pstack · 21a2ea8](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack)。选取 3 个主要模块，并加入 arena 和 maintain-verification-skill。

以上提交用于追溯选型。安装器首次访问上游时获取当前默认分支并记录实际版本。上游工具可能依赖不同宿主、人工确认或并行能力，请按所在项目的授权与运行条件使用。
