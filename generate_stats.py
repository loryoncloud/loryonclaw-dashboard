#!/usr/bin/env python3
"""
生成 Dashboard 静态数据
从本地 session transcripts 和 Like·AI 缓存读取数据
输出到 data/stats.json
"""

import json
import os
from pathlib import Path
from datetime import datetime

# 路径配置
AGENTS_DIR = Path.home() / ".openclaw/agents"
LIKEAI_CACHE = Path.home() / ".openclaw/shared/async-issue-manager/.cache/likeai_stats.json"
OUTPUT_DIR = Path(__file__).parent / "data"


def load_session_transcripts():
    """从 agents 目录加载 session transcript 文件获取 usage 数据"""
    sessions = []
    
    if not AGENTS_DIR.exists():
        return sessions
    
    for agent_dir in AGENTS_DIR.iterdir():
        if not agent_dir.is_dir():
            continue
        
        agent_name = agent_dir.name
        sessions_dir = agent_dir / "sessions"
        
        if not sessions_dir.exists():
            continue
        
        for jsonl_file in sessions_dir.glob("*.jsonl"):
            try:
                session_id = jsonl_file.stem
                total_input = 0
                total_output = 0
                request_count = 0
                last_model = ""
                
                with open(jsonl_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            record = json.loads(line)
                            if record.get('type') == 'message':
                                msg = record.get('message', {})
                                if msg.get('role') == 'assistant' and 'usage' in msg:
                                    usage = msg['usage']
                                    total_input += usage.get('input', 0)
                                    total_output += usage.get('output', 0)
                                    request_count += 1
                                    last_model = msg.get('model', '')
                        except json.JSONDecodeError:
                            continue
                
                if request_count > 0:
                    sessions.append({
                        "session_id": session_id,
                        "agent": agent_name,
                        "input_tokens": total_input,
                        "output_tokens": total_output,
                        "total_tokens": total_input + total_output,
                        "requests": request_count,
                        "model": last_model
                    })
            except Exception as e:
                print(f"Error processing {jsonl_file}: {e}")
                continue
    
    sessions.sort(key=lambda x: x['total_tokens'], reverse=True)
    return sessions


def load_likeai_stats():
    """加载 Like·AI 统计数据"""
    if LIKEAI_CACHE.exists():
        try:
            return json.loads(LIKEAI_CACHE.read_text(encoding='utf-8'))
        except:
            return None
    return None


def generate_stats():
    """生成统计数据"""
    print("🔄 正在生成统计数据...")
    
    # 加载 session 数据
    sessions = load_session_transcripts()
    print(f"   - 加载了 {len(sessions)} 个 sessions")
    
    # 汇总统计
    total_input = sum(s['input_tokens'] for s in sessions)
    total_output = sum(s['output_tokens'] for s in sessions)
    total_requests = sum(s['requests'] for s in sessions)
    
    # 按 agent 分组
    by_agent = {}
    for s in sessions:
        agent = s.get('agent', 'unknown')
        if agent not in by_agent:
            by_agent[agent] = {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "requests": 0,
                "sessions": 0
            }
        by_agent[agent]["input_tokens"] += s['input_tokens']
        by_agent[agent]["output_tokens"] += s['output_tokens']
        by_agent[agent]["total_tokens"] += s['total_tokens']
        by_agent[agent]["requests"] += s['requests']
        by_agent[agent]["sessions"] += 1
    
    agents_list = [{"name": k, **v} for k, v in by_agent.items()]
    agents_list.sort(key=lambda x: x['total_tokens'], reverse=True)
    print(f"   - 统计了 {len(agents_list)} 个 agents")
    
    # 加载 Like·AI 数据
    likeai = load_likeai_stats()
    if likeai:
        print("   - 加载了 Like·AI 统计数据")
    
    # 构建输出数据
    data = {
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "total_tokens": total_input + total_output,
            "total_requests": total_requests,
            "session_count": len(sessions),
            "agent_count": len(by_agent)
        },
        "by_agent": agents_list,
        "likeai": likeai
    }
    
    # 输出到文件
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / "stats.json"
    output_file.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"✅ 统计数据已生成: {output_file}")
    
    return data


if __name__ == "__main__":
    generate_stats()
