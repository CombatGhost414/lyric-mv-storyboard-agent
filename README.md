# 歌词 MV 分镜助手 · Lyric MV Storyboard Agent

Merry Shipmas · Fetch.ai「Get your agent hired」项目。雇它：给歌词 + 逐句时间，返回逐镜分镜表（场景 / 景别 / 运镜 / 字幕样式 / 短语级字幕拆分 / 可直接粘贴的生图生视频提示词）。确定性规则引擎，无外部 API 也能跑；示例数据为 simulated。

**在线 demo（GitHub Pages，纯前端，无需登录）：** https://CombatGhost414.github.io/lyric-mv-storyboard-agent/ （占位，仓库开启 Pages 后生效）

**一条示例 prompt（ASI:One 里直接发）：**
`character: a young swordsman in white robes, long black hair in a topknot` 换行后粘贴带时间的歌词，如 `0.0 夜色漫过青石巷` 每行一句（也支持 LRC `[00:12.50]歌词` 和纯歌词；可选首行 `style: 武侠`，预设：古风战歌 / DV记录片 / 水彩动画 / 武侠）。

## 功能

- 三种输入解析：纯歌词 / `秒数 歌词` / LRC
- 逐句一镜；重复歌词行自动换角度、换时刻、换景别，不重复画面
- 4 种风格预设（古风战歌 / DV记录片 / 水彩动画 / 武侠），含色板、字幕样式、运镜池
- 锁定角色描述注入每条提示词，保持人物一致
- 短语级字幕拆分；导出 Markdown / CSV；逐行复制提示词
- 空输入 / 未知风格时返回备选分镜并说明，不报错

## 本地运行

静态 demo（与线上 Pages 相同，单文件）：

```bash
open docs/index.html        # 或任意静态服务器托管 docs/
```

Python 版 demo（单命令，无登录）：

```bash
python3 server.py           # http://localhost:8765
```

## Fetch.ai agent

```bash
cp .env.example .env
python3 -c "import secrets; print(secrets.token_hex(24))"   # 生成 AGENT_SEED 填入 .env，勿提交
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python3 register_stub.py          # 打印 agent1q... 地址与 profile URL
python3 agent.py --local-test "0.0 夜色漫过青石巷"   # 离线测 handler
python3 agent.py                  # 启动 uAgent（Chat Protocol 立即 ack，15s 内回复，超时/失败给备选）
```

结构按官方 starter（nerdconf/shipmas-starter/fetch-agent）：ack、15 秒 deadline、.env seed、register_stub、Inspector Connect → Mailbox。

## Agentverse 注册

1. `python3 agent.py` 后打开终端打印的 Agent Inspector URL，点 Connect → Mailbox（Chat Protocol 开启）。
2. 在 Agentverse 给 agent 写 Profile README / 描述，便于 ASI:One 发现索引。
3. 在 Inspector 或 ASI:One 用直达地址测一条查询，确认 <15s 回复。
4. 把 profile URL 粘到 app.merryshipmas.com 项目页，点 Connect your app，把 MS_PROJECT_ID / MS_INGEST_KEY 填回 .env。
5. 评审期保持在线：本地 mailbox 进程在电脑休眠时会停，正式提交前部署到 Railway / Render / Fly.io / Agentverse Hosted。

- Agent address: `agent1q...`（待填，register_stub.py 输出）
- Agentverse profile: `https://agentverse.ai/agents/details/<address>/profile`（待填）
- ASI:One 直达链接：（待填，注册后从 ASI:One 复制）

## fetch_users_ping.py

```bash
AGENT_ADDRESS=agent1q... python3 fetch_users_ping.py
```

以另一个 uAgent 身份发 Chat Protocol 示例歌词并打印回复，验证 agent 可被雇佣调用。

## 测试

```bash
python3 -m unittest discover -s tests -v   # 9 tests: 成功 / 改输入 / 失败
```

`docs/index.html` 内的 JS 引擎为 `storyboard.py` 的逐行移植，示例输入下输出与 Python 版逐字段一致（node 验证）。

## 30 秒评委 walkthrough

1. 打开 demo，示例已载入：8 行歌词一键成 8 镜（5s）。
2. 指第 1、5 行同词不同景，锁定角色出现在每条提示词里（10s）。
3. 切风格预设重新生成，复制一条提示词，导出 CSV（10s）。
4. ASI:One 里雇 agent 发同样歌词，秒回分镜表（5s）。

## 说明

- 引擎为确定性规则 + 模板，不依赖 LLM credits；示例歌词与角色为 simulated。
- agent 密钥只走 .env，仓库不含任何真实凭证。
