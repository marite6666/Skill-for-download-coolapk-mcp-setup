"""Run from the project directory with its venv. Only emit allowlisted diagnostics."""
import asyncio
import json
import os
import sys
from pathlib import Path
from importlib.metadata import version

REQUIRED = {'coolapk_login_status', 'coolapk_search', 'coolapk_feed_detail'}


async def check(report):
    report['stage'] = 'dependencies'
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    report['sdk'] = version('mcp')
    report['project'] = version('coolapk-mcp-pro')
    report['stage'] = 'launcher'
    cwd = Path.cwd()
    launcher = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else cwd.parent / 'coolapk_dsh.py'
    if not launcher.is_file():
        raise FileNotFoundError()
    server = StdioServerParameters(command=sys.executable, args=['-B', str(launcher.resolve())],
        cwd=str(cwd), env={'COOLAPK_LOGIN_MODE': 'native', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
    report['stage'] = 'stdio'
    with open(os.devnull, 'w') as quiet:
        async with stdio_client(server, errlog=quiet) as streams, ClientSession(*streams) as session:
            await session.initialize()
            report['stage'] = 'tools'
            tools = {t.name: t for t in (await session.list_tools()).tools}
            report['tool_count'] = len(tools)
            report['missing'] = sorted(REQUIRED.difference(tools))
            if report['missing']:
                return 2
            fields = tools['coolapk_feed_detail'].inputSchema.get('properties', {})
            report['legacy_anyOf'] = [key for key in ('feed_id', 'comment_keyword') if 'anyOf' in fields.get(key, {})]
            report['stage'] = 'local_status'
            result = await session.call_tool('coolapk_login_status', {})
            if result.isError:
                return 2
            data = json.loads(result.content[0].text)
            if not isinstance(data, dict) or data.get('error') or type(data.get('is_logged_in')) is not bool:
                return 2
            report['logged_in'] = data['is_logged_in']
            report['stage'] = 'done'
            if report['legacy_anyOf']:
                return 2
            return 0 if report['logged_in'] else 3


if __name__ == '__main__':
    output = {'scope': 'local_stdio_only'}
    try:
        code = asyncio.run(asyncio.wait_for(check(output), timeout=60))
    except Exception as exc:
        output['error_type'] = type(exc).__name__
        code = 2
    print(json.dumps(output, ensure_ascii=False))
    raise SystemExit(code)
