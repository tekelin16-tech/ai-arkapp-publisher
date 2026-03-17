#!/usr/bin/env python3
"""
AI 學院 - 文章生成（直接调用 Zhipu API）
"""

import json
import os
import random
import requests
from datetime import datetime

DRAFT_DIR = os.path.join(os.path.dirname(__file__), '..', '草稿')
os.makedirs(DRAFT_DIR, exist_ok=True)

# Moonshot (Kimi) API 配置
API_KEY = "sk-UmoNFBuwdGG9BfWjLNTvKAkjFzp0tXVCsrGfnTxyuwU8mo1l"
API_URL = "https://api.moonshot.cn/v1/chat/completions"
API_MODEL = "kimi-k2.5"

# OpenClaw 深度主题
OPENCLAW_TOPICS = {
    "ClawHub": [
        "OpenClaw Skill 開發完整指南：從構思到上架",
        "ClawHub 生態系統架構解析與商業模式",
        "企業級 Skill 開發：安全、權限與版本控制",
        "Skill 性能優化：從原型到生產環境",
    ],
    "OpenClaw": [
        "OpenClaw 核心架構：Gateway、Node、Session 協同工作原理",
        "自建 OpenClaw 私有部署完整教學",
        "OpenClaw 與其他 AI 框架的技術對比",
        "OpenClaw 源碼解讀：關鍵模組實現分析",
    ],
    "Claude Code": [
        "Claude Code 大型專案重構實戰案例",
        "Spec Kit 規範驅動開發：AI 自動完成複雜系統",
        "Claude Code 取代傳統 IDE 的深度評測",
        "Claude Code + OpenClaw 整合開發實戰",
    ]
}

def get_deep_prompt(category, topic):
    """深度写作提示词"""
    return f"""你是資深的 AI 基礎設施技術專家，專精 OpenClaw 生態系統。

請撰寫一篇關於「{topic}」的深度技術文章（屬於「{category}」專區）。

## 必須包含

### 1. 前言（200字）
- 問題背景
- 本文目標
- 預期收獲

### 2. 核心概念（400字）
- 關鍵術語解釋
- 技術原理說明
- 架構概覽

### 3. 實作指南（1500字，分2-3小節）
- 環境準備（含安裝命令）
- 具體步驟（含可執行程式碼）
- 配置檔案範例
- 測試驗證

### 4. 進階主題（600字）
- 性能優化技巧
- 安全考量
- 生產環境最佳實踐

### 5. 常見問題（300字）
- 至少 3 個 Q&A

### 6. 總結（200字）
- 重點回顧
- 延伸學習資源
- 未來展望

## 寫作要求
- 使用繁體中文
- 必須包含可執行的程式碼範例（Python/Bash/YAML）
- 必須包含配置檔案
- 總字數不少於 3000 字
- 使用 Markdown 格式
- 標題用 # 開頭

請直接輸出文章內容："""

def generate_article(category, topic):
    """生成深度技術文章"""
    
    prompt = get_deep_prompt(category, topic)
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": API_MODEL,
        "messages": [
            {"role": "system", "content": "你是資深 AI 基礎設施技術專家，擅長深度技術寫作。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.6,
        "max_tokens": 8000
    }
    
    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=300)
        response.raise_for_status()
        
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        
        # 解析标题
        lines = content.strip().split('\n')
        title = topic
        for line in lines[:5]:
            if line.startswith('# '):
                title = line[2:].strip()
                break
        
        return title, content
        
    except Exception as e:
        print(f"❌ API 調用失敗: {e}")
        # 返回备用内容
        return topic, f"# {topic}\n\n[API 調用失敗，請稍後重試]\n\n錯誤: {str(e)}"

def save_draft(title, content, category):
    """保存草稿"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in "-_ " else "_" for c in title[:40])
    filename = f"{timestamp}_{safe_title}.md"
    filepath = os.path.join(DRAFT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"# {title}\n\n")
        f.write(f"**分類**: {category}\n")
        f.write(f"**日期**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**字數**: {len(content)} 字\n\n")
        f.write("---\n\n")
        f.write(content)
    
    return filepath

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--category', '-c', default='ClawHub', 
                       choices=['ClawHub', 'OpenClaw', 'Claude Code'])
    parser.add_argument('--topic', '-t', help='指定主题（可选）')
    args = parser.parse_args()
    
    print("=" * 70)
    print("🎓 AI 學院 - 深度技術文章生成")
    print("=" * 70)
    
    # 選擇主題
    if args.topic:
        topic = args.topic
    else:
        topic = random.choice(OPENCLAW_TOPICS[args.category])
    
    print(f"\n📝 專區：{args.category}")
    print(f"💡 主題：{topic}")
    
    # 生成文章
    print("\n⏳ 正在生成深度技術文章（使用 GLM-4-Plus）...")
    print("   預計需時：60-120 秒\n")
    
    title, content = generate_article(args.category, topic)
    
    print(f"✅ 標題：{title}")
    print(f"📄 字數：{len(content)} 字")
    
    # 檢查內容品質
    has_code = "```" in content
    has_config = "yaml" in content.lower() or "json" in content.lower() or ".conf" in content
    has_qa = "Q:" in content or "Q1" in content or "問：" in content
    
    print(f"\n📊 內容檢查：")
    print(f"   {'✅' if has_code else '❌'} 程式碼範例")
    print(f"   {'✅' if has_config else '❌'} 配置檔案")
    print(f"   {'✅' if has_qa else '❌'} 常見問題")
    print(f"   {'✅' if len(content) >= 2000 else '❌'} 字數足夠（>2000）")
    
    # 保存
    print("\n💾 保存草稿...")
    filepath = save_draft(title, content, args.category)
    print(f"✅ 已保存：{filepath}")
    
    # 显示预览
    print("\n" + "=" * 70)
    print("📄 文章預覽（前 1500 字）")
    print("=" * 70)
    print(content[:1500])
    if len(content) > 1500:
        print(f"\n... [還有 {len(content)-1500} 字] ...")
    
    print("\n" + "=" * 70)
    print("✅ 文章生成完成！")
    print("=" * 70)

if __name__ == "__main__":
    main()
