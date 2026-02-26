# LoryonClaw Dashboard

Token & API 使用统计面板

## 功能

- ☁️ Like·AI API 统计（请求数、Token 数、剩余时间）
- 🤖 本地 Agent 统计（按 Agent 分组的 Token 使用量）
- 📊 自动刷新（每分钟）

## 部署

### Cloudflare Pages

1. 连接此仓库到 Cloudflare Pages
2. 构建命令：`python3 generate_stats.py`
3. 输出目录：`.`（根目录）
4. 配置域名：`dashboard.loryonclaw.me`

### 数据更新

数据通过 `generate_stats.py` 生成，需要定期运行以更新统计。

```bash
python3 generate_stats.py
```

## 文件结构

```
├── index.html          # Dashboard 页面
├── generate_stats.py   # 数据生成脚本
├── data/
│   └── stats.json      # 统计数据
└── README.md
```
