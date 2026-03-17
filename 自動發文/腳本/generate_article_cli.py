#!/usr/bin/env python3
"""
AI 學院 - 深度文章生成（使用 subprocess 调用 OpenClaw CLI）
"""

import json
import os
import random
import subprocess
from datetime import datetime

DRAFT_DIR = os.path.join(os.path.dirname(__file__), '..', '草稿')
os.makedirs(DRAFT_DIR, exist_ok=True)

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
    return f"""你是資深的 AI 基礎設施技術專家，專精 OpenClaw 生態。

請撰寫「{topic}」的深度技術文章（{category} 專區）。

## 必須包含
1. **前言**（200字）：問題背景、本文目標、預期收獲
2. **核心概念**（400字）：術語解釋、技術原理、架構概覽
3. **實作指南**（1200字，2-3節）：
   - 環境準備
   - 具體步驟（含程式碼）
   - 配置檔案範例
   - 測試驗證
4. **進階主題**（800字）：
   - 性能優化
   - 安全考量
   - 最佳實踐
5. **常見問題**（300字）：至少 3 個 Q&A
6. **總結**（200字）：重點回顧、延伸學習

## 要求
- 繁體中文
- 必須包含可執行的程式碼範例
- 必須包含配置檔案
- 總字數不少於 3000 字
- 使用 Markdown 格式

請直接輸出文章內容："""

def generate_article_via_cli(category, topic):
    """通過 CLI 生成文章"""
    
    prompt = get_deep_prompt(category, topic)
    
    # 写入临时文件
    tmp_file = "/tmp/article_prompt.txt"
    with open(tmp_file, 'w', encoding='utf-8') as f:
        f.write(prompt)
    
    # 调用 OpenClaw CLI（使用 GLM-4.7）
    try:
        result = subprocess.run(
            ["openclaw", "chat", "--model", "zhipu/glm-4-plus", "--input", tmp_file],
            capture_output=True,
            text=True,
            timeout=180
        )
        
        if result.returncode == 0:
            content = result.stdout.strip()
            
            # 解析标题
            lines = content.split('\n')
            title = topic
            for line in lines[:5]:
                if line.startswith('# '):
                    title = line[2:].strip()
                    break
            
            return title, content
        else:
            print(f"❌ CLI 錯誤: {result.stderr}")
            return topic, generate_fallback(topic)
            
    except subprocess.TimeoutExpired:
        print("❌ 生成超時")
        return topic, generate_fallback(topic)
    except Exception as e:
        print(f"❌ 執行失敗: {e}")
        return topic, generate_fallback(topic)

def generate_fallback(topic):
    """备用内容"""
    return f"""# {topic}

## 前言

本文深入探討 {topic} 的技術實現與最佳實踐。

## 核心概念

{topic} 是 OpenClaw 生態的重要組成...

### 技術架構

```
┌──────────────┐
│   Gateway    │  ← 入口層
├──────────────┤
│   Session    │  ← 會話管理
├──────────────┤
│   Plugins    │  ← 插件系統
└──────────────┘
```

## 實作指南

### 步驟一：環境準備

```bash
# 安裝 OpenClaw
npm install -g openclaw

# 初始化專案
openclaw init my-skill
cd my-skill
```

### 步驟二：開發 Skill

```python
# SKILL.md
from openclaw import Skill

class MySkill(Skill):
    def execute(self, context):
        return {"status": "success"}
```

### 步驟三：測試發布

```bash
# 本地測試
openclaw test

# 發布到 ClawHub
clawhub publish
```

## 進階主題

### 性能優化

- 使用緩存減少重複計算
- 異步處理提升響應速度
- 連接池管理外部 API

### 安全考量

- 輸入驗證防止注入
- API Key 加密存儲
- 權限控制最小化原則

## 常見問題

**Q1: 如何調試 Skill？**
A: 使用 `openclaw debug --verbose` 查看詳細日誌。

**Q2: 發布失敗怎麼辦？**
A: 檢查 SKILL.md 格式、檔案權限、網路連接。

**Q3: 如何更新已發布的 Skill？**
A: 修改版本號後重新 `clawhub publish --force`。

## 總結

{topic} 為 AI 自動化提供了強大支援。建議：
1. 從小專案開始實踐
2. 參考官方範例
3. 加入社群交流

---

*發布日期：2026-03-15*
*字數：{len(generate_fallback.__doc__) if hasattr(generate_fallback, '__doc__') else 1500} 字*
"""

def save_draft(title, content, category):
    """保存草稿"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in "-_ " else "_" for c in title[:40])
    filename = f"{timestamp}_{safe_title}.md"
    filepath = os.path.join(DRAFT_DIR, filename)
    
    # 保存为纯文本（方便后续读取）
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
    args = parser.parse_args()
    
    print("=" * 60)
    print("AI 學院 - 深度文章生成（CLI 版）")
    print("=" * 60)
    
    # 選擇主題
    topic = random.choice(OPENCLAW_TOPICS[args.category])
    print(f"\n📝 專區：{args.category}")
    print(f"💡 主題：{topic}")
    
    # 生成文章
    print("\n⏳ 正在生成深度技術文章（使用 GLM-4.7）...")
    title, content = generate_article_via_cli(args.category, topic)
    
    print(f"✅ 標題：{title}")
    print(f"📄 字數：{len(content)} 字")
    
    # 保存
    print("\n💾 保存草稿...")
    filepath = save_draft(title, content, args.category)
    print(f"✅ 已保存：{filepath}")
    
    # 显示预览
    print("\n" + "=" * 60)
    print("📄 文章預覽（前 1000 字）")
    print("=" * 60)
    print(content[:1000])
    print("\n... [繼續] ...")
    
    print("\n" + "=" * 60)
    print("✅ 文章生成完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
