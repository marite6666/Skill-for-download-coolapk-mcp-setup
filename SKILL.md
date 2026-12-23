---
name: coolapk-mcp-setup
description: "macOS 的 DSH Desktop 安装、迁移、升级和排查酷安 MCP（coolapk-mcp-pro）：工具不显示、账号掉线、重新登录、搜索失败、stdio 验收和专项缓存清理。仅查酷安帖子时直接用现有 MCP。"
---

# 酷安 MCP：安装与维护（macOS / DSH Desktop）

先识别任务。**已有环境先诊断，不要一律重装**。只查公开帖子直接用现有工具。安装与修复用本机 stdio，不开放端口。只清理时跳至最后一节。不要擅自重启 DSH 或关掉用户的浏览器。

## 1. 找到环境

- 从当前 Desktop 配置 `mcp-manager → config.servers.coolapk` 获取 command、args、cwd。默认配置 `${DSH_HOME:-$HOME/.dsh}/profiles/desktop/cordis.patch.yml`。只过滤目标键，不向对话输出其他服务、模型和凭据。已有环境用 cwd 作项目根；未配置才在用户指定安装父目录下建立 `coolapk-mcp-pro`。以下命令使用项目根作为工作目录，路径含空格必须加引号。
- 已验证基线：macOS、Python 3.12、项目 0.7.1、MCP SDK 1.30.0；对应上游提交 `1af9894a8c6549a7abf9cf57c95cf0924a66a882`。不是最低要求。用户曾反馈酷安 Android 16.7.5 环境可搜索，15.1.1 环境报错；不等于作者保证兼容。不要记录用户标识、凭据、验证码或登录日志。
- 先检查 `.venv/bin/python -V`、`.venv/bin/python -m pip check`、Git 状态和启动器是否存在。检查通过就跳到验收。Git 有改动不 reset。不要迁移整个虚拟环境，路径变了需重建并核对启动路径。

## 2. 全新安装（仅在目标目录不存在时）

在选定父目录运行，失败即停。先确认 Python 可用（要求 ≥3.10，优先 3.12），版本不同先核对上游 pyproject。源仓库 https://github.com/yufeng-liang/coolapk-mcp-pro 。

```bash
set -e
git clone https://github.com/yufeng-liang/coolapk-mcp-pro.git coolapk-mcp-pro
cd coolapk-mcp-pro
git checkout --detach 1af9894a8c6549a7abf9cf57c95cf0924a66a882
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir -e . 'mcp==1.30.0'
.venv/bin/python -m pip check
```

本机使用项目外的 `../coolapk_dsh.py`，运行时只把两个互斥类型的 anyOf 适配成 oneOf，不修改项目源码。首次创建时用下方内容，已存在先读后比对，不覆盖用户修改。未来版本若有不同定义，不做全局替换。

```python
from coolapk_mcp.server import mcp

if __name__ == '__main__':
    tool = mcp._tool_manager.get_tool('coolapk_feed_detail')
    fields = tool.parameters.get('properties', {}) if tool else {}
    for key, other in [('feed_id', 'integer'), ('comment_keyword', 'null')]:
        f = fields.get(key, {})
        if f.get('anyOf') == [{'type': 'string'}, {'type': other}]:
            f['oneOf'] = f.pop('anyOf')
    mcp.run(transport='stdio')
```

## 3. 连接到 DSH

优先在已有的 MCP 管理器中维护一个 `coolapk` 条目。下方是**合并目标**，不能盲目整段追加。P 代表项目根的绝对路径，A 代表启动器的绝对路径，写入前替换为真实值；不要将 P、A、~ 或变量写入 YAML。

```yaml
- id: mcp-manager
  config:
    servers:
      coolapk:
        enabled: true
        transport: stdio
        command: 'P/.venv/bin/python'
        args: ['A']
        cwd: 'P'
        env:
          COOLAPK_LOGIN_MODE: native
          PYTHONUTF8: '1'
        toolLoading: eager
        startupTimeoutMs: 60000
```

- 修改前先核对当前 profile 和实际生效的合并层，备份原 patch（时间戳、权限 0600）。同配置则不写。patch 中的 `- id:` 修改已有项，凭空添加 `mcp-server-coolapk` 会被跳过。不能改生成的 `cordis.yml`。管理器的 config 可能整体替换，保留所有其他键、服务器、注释及模型设置；若无法确定来源或出现重复注册，先停下查明。写前比较快照，发现并发修改重新合并。解析写后文件并检查只有目标配置变化。
- 若 DSH 版本支持，使用其 `@deepseek-ai/dsh-app-boot` 的 `readBundlePatches` 和 `composeEntries` 核对生效配置，管理器 `.Config(...).servers.get()` 读取条目，先复制再传给校验器。若工具不可用，在设置中检查服务。不能把单独启动服务成功当成 DSH 已注册。仅重连目标服务；若没有重连入口，请用户自行 ⌘Q 后重开、新建会话，不要杀进程。

## 4. 分阶段验收、登录与续期

1. 本 Skill 同目录有 `doctor.py`。从项目根用 `.venv/bin/python -B "${DSH_HOME:-$HOME/.dsh}/skills/coolapk-mcp-setup/doctor.py"`；启动器不在默认位置时追加启动器绝对路径。它只启动短期 stdio 会话，检查工具列表及本机登录布尔值，不搜索。若 Skill 已迁移，按实际文件位置调用。不要直接展示登录状态工具的原始结果。
2. `logged_in=false` 或业务返回 `auth_expired`：请用户在项目根的本人终端运行 `COOLAPK_LOGIN_MODE=native .venv/bin/coolapk login --web`，由本人在浏览器完成授权。不要代填账号、短信、扫码或验证码，不让用户粘贴 Cookie、Token、完整终端输出。失败检查 Chrome / Edge 是否可用和授权窗口是否超时。完成后再跑检查。不要自动删除登录缓存。仅布尔值为真不证明服务端登录有效。
3. 当前 DSH 工具列表应有 `mcp__coolapk__coolapk_search`、`mcp__coolapk__coolapk_login_status`、`mcp__coolapk__coolapk_feed_detail`。0.7.1 预期 17 个工具，升级后按功能而非数量判断。
4. 用户要求联调时用已配置的 `coolapk_search(keyword='小米手机')` 仅查一次公开帖子，确认返回真实列表而非 error 对象，报告至多三条公开标题或数量，不打印用户标识。需要详情验收才取一条公开帖，`with_replies=false`。不改用网页搜索伪装成功。重连后仍失败按下表分类。

## 5. 快速排查

| 现象 | 下一步 |
|---|---|
| 进程起不来、ENOENT、ModuleNotFoundError | 核对绝对路径、可执行权限、cwd、venv 是否移动；用同一解释器检查依赖。不要修改系统 Python。 |
| stdio 通过，DSH 没工具 | 查 profile、合并后条目是否启用、是否重复、是否在新会话，检查错误 `patch: entry … not found`。 |
| 详情参数 anyOf 被拒 | 核对适配启动器是否实际作为 args 加载，检查仅两个互斥字段是否适配。 |
| 本地已登录但服务端说过期 | 核对 DSH 与终端使用同一用户、同一登录模式；本人重新网页授权，重连后单次复测。 |
| config / libauth / 签名数据缺失 | 与登录过期不同。停止重试，记录版本和脱敏错误，查上游兼容性公告或提交问题，不生成、导出或复制签名材料。 |
| captcha、429、403、567 | 停止批量请求；按提示冷却或本人完成验证。区分图片 CDN 与 API 错误，不反复重登。 |
| 网页获取 SSRF blocked、198.18.x.x | 区分网页抓取与 MCP；只查 DNS、代理状态，不关闭 SSRF 防护，不擅改全局网络。 |
| PI_AI_ERROR / invalid_prompt | 属于模型请求阶段，不能凭截图断言原因。新会话做最小对照，检查脱敏错误类别与返回体大小。 |

## 6. 升级、回滚与清理

- 升级前记录提交、版本、现有路径；先在独立目录验证再切换。失败仅恢复本次改动的服务项，保留同步发生的其他设置变化。问题入口 https://github.com/yufeng-liang/coolapk-mcp-pro/issues 。
- 仅在明确要求时清理：先列路径、大小和来源，确认解析后绝对路径在项目范围且不经过符号链接；只删有对应源码的 `__pycache__/*.pyc`、已确认属于本次的临时探测副本；不删整个 venv、egg-info、Git、登录数据、恢复副本、安装包、配置备份，不清全局 pip 缓存。清理后用 `-B` 和 `PYTHONDONTWRITEBYTECODE=1` 验证；字节码以后可能再生。
- 最终只汇报：实际改动与备份、依赖/握手/当前 DSH/登录/业务请求分别是否通过、清理量、仍需用户的动作。未测项写未测。
