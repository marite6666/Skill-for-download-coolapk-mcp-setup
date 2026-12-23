使用的项目:[coolapk-mcp-setup](https://github.com/yufeng-liang/coolapk-mcp-pro)

## 一、安装修理跟维护coolapk-mcp-setup的Skill
将coolapk-mcp-setup的安装、DSH 注册、验收和账号失效排查整理成一个本地 Skill，方便给DSH使用  
名称：`coolapk-mcp-setup`

已整理以下功能：

| 功能 | 状态 |
|---|---|
| 自动化安装流程 | ✅ |
| Python 虚拟环境配置 | ✅ |
| DSH MCP 注册与兼容性适配 | ✅ |
| 账号失效、重新登录排查 | ✅ |
| 搜索失败与网络异常排查 | ✅ |
| 工具不显示问题排查 | ✅ |
| 升级、备份与回滚 | ✅ |
| 一键健康检查脚本 | ✅ |
| 专项缓存清理 | ✅ |

## 二、怎么使用？
下载skill.md(skill) 和 doctor.py(问题诊断脚本)  
agent导入skill.md

直接对 AI 说：

> 帮我安装酷安 MCP，使用 coolapk-mcp-setup 技能。

或者：

> 酷安 MCP 好像掉登录了，帮我检查并修复。

> 帮我全面检查酷安 MCP 的运行状态。

> 帮我升级酷安 MCP，并保留原有登录状态。
