#!/usr/bin/env python3
"""
AI 學院自動發文系統 - 系列文章生成模組
用途：系列文章模式，循序選擇主題
"""

import json
import os
import requests
import time
from datetime import datetime

# 配置
DRAFT_DIR = os.path.join(os.path.dirname(__file__), '..', '草稿')
os.makedirs(DRAFT_DIR, exist_ok=True)
STATE_FILE = os.path.join(os.path.dirname(__file__), '..', 'series_state.json')

# 系列文章配置
SERIES_TOPICS = {
    "ClawHub": [
        {
            "day": 1,
            "title": "OpenClaw Skill 開發完整指南：從構思到上架",
            "keywords": ["Skill", "開發", "部署", "測試", "AI框架"],
            "category": "ClawHub"
        },
        {
            "day": 2,
            "title": "Skill 測試與優化：確保穩定運行",
            "keywords": ["測試", "優化", "性能", "Bug", "最佳實踐"],
            "category": "ClawHub"
        },
        {
            "day": 3,
            "title": "進階 Skill 功能：記憶、Webhook 與整合",
            "keywords": ["記憶", "Webhook", "整合", "API", "進階"],
            "category": "ClawHub"
        },
        {
            "day": 4,
            "title": "企業級 Skill 開發：安全、權限與版本控制",
            "keywords": ["安全", "權限", "版本控制", "企業", "Git"],
            "category": "ClawHub"
        },
        {
            "day": 5,
            "title": "Skill 商業化：上架 ClawHub 與生態經營",
            "keywords": ["商業化", "上架", "ClawHub", "生態", "營收"],
            "category": "ClawHub"
        },
        {
            "day": 6,
            "title": "Skill 最佳實踐：從學習到精通",
            "keywords": ["最佳實踐", "精通", "案例", "教訓", "經驗"],
            "category": "ClawHub"
        },
        {
            "day": 7,
            "title": "Skill 未來展望：AI 框架的演進方向",
            "keywords": ["未來", "展望", "演進", "趨勢", "AI"],
            "category": "ClawHub"
        }
    ],
    "OpenClaw": [
        {
            "day": 1,
            "title": "OpenClaw 核心架構：Gateway、Node、Session 協同工作原理",
            "keywords": ["架構", "Gateway", "Node", "Session", "協同"],
            "category": "OpenClaw"
        },
        {
            "day": 2,
            "title": "OpenClaw 服務發現與負載均衡機制",
            "keywords": ["服務發現", "負載均衡", "分佈式", "高可用", "架構"],
            "category": "OpenClaw"
        },
        {
            "day": 3,
            "title": "OpenClaw 記憶系統深度解析：LanceDB 與向量搜尋",
            "keywords": ["記憶", "LanceDB", "向量搜尋", "Embedding", "RAG"],
            "category": "OpenClaw"
        },
        {
            "day": 4,
            "title": "OpenClaw 安全模型：認證、授權與隔離",
            "keywords": ["安全", "認證", "授權", "隔離", "權限"],
            "category": "OpenClaw"
        },
        {
            "day": 5,
            "title": "OpenClaw 配置系統：動態加載與熱重載",
            "keywords": ["配置", "動態加載", "熱重載", "YAML", "管理"],
            "category": "OpenClaw"
        },
        {
            "day": 6,
            "title": "OpenClaw 監控與日誌：實時監控與問題排查",
            "keywords": ["監控", "日誌", "問題排查", "可觀測性", "運維"],
            "category": "OpenClaw"
        },
        {
            "day": 7,
            "title": "OpenClaw 部署實戰：Docker、Kubernetes 與私有雲",
            "keywords": ["部署", "Docker", "Kubernetes", "私有雲", "運維"],
            "category": "OpenClaw"
        }
    ],
    "Claude-Code": [
        {
            "day": 1,
            "title": "Claude Code 入門指南：安裝、配置與第一次對話",
            "keywords": ["安裝", "配置", "入門", "Claude Code", "AI助手"],
            "category": "Claude Code"
        },
        {
            "day": 2,
            "title": "Claude Code 基本指令大全：從讀取檔案到修改程式碼",
            "keywords": ["指令", "read", "edit", "exec", "search", "基礎操作"],
            "category": "Claude Code"
        },
        {
            "day": 3,
            "title": "用 Claude Code 進行程式碼分析與重構",
            "keywords": ["程式碼分析", "重構", "最佳實踐", "大型專案", "架構"],
            "category": "Claude Code"
        },
        {
            "day": 4,
            "title": "Spec Kit 規範驅動開發：讓 AI 自動完成大型專案",
            "keywords": ["Spec Kit", "規範驅動", "自動化", "系統設計", "AI"],
            "category": "Claude Code"
        },
        {
            "day": 5,
            "title": "Claude Code 測試與 QA：自動化測試完整指南",
            "keywords": ["測試", "QA", "品質保證", "自動化", "CI/CD"],
            "category": "Claude Code"
        },
        {
            "day": 6,
            "title": "Claude Code 團隊協作：多人開發最佳實踐",
            "keywords": ["團隊", "協作", "工作流", "版本控制", "Git"],
            "category": "Claude Code"
        },
        {
            "day": 7,
            "title": "Claude Code 未來功能與演進",
            "keywords": ["未來", "演進", "趨勢", "AI", "開發"],
            "category": "Claude Code"
        }
    ]
}

def load_state():
    """讀取狀態"""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            try:
                return json.load(f)
            except:
                pass
    return {
        "current_series": "ClawHub",
        "current_day": 1,
        "last_update": None
    }

def save_state(state):
    """保存狀態"""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f)

def get_series_topic():
    """
    從 series_state.json 讀取系列狀態，返回下一篇待發文章
    - 使用正確的 series_state.json 檔案
    - 找到當前系列的下一篇 pending 文章
    - 系列完成後自動切換到下一個系列
    """
    state = load_state()
    current_series = state.get("current_series", "ClawHub")
    series_data = state.get("series", {})

    # 獲取當前系列的文章列表
    series_info = series_data.get(current_series, {})
    articles = series_info.get("articles", [])

    if not articles:
        print(f"⚠️  系列 {current_series} 沒有文章資料，使用預設主題...")
        return "AI新知", {
            "title": "AI 工具精選：提升你的生產力",
            "keywords": ["AI", "工具", "生產力"],
            "category": "AI新知"
        }

    # 找到下一篇 pending 文章
    next_article_index = series_info.get("next_article", 1) - 1  # 轉換為 0-index
    next_article = None

    for i, article in enumerate(articles):
        if article.get("status") == "pending":
            next_article = article
            next_article_index = i
            break

    if not next_article:
        # 系列完成，切換到下一個系列
        print(f"✅ 系列 {current_series} 已完成，切換到下一個系列...")
        series_names = list(series_data.keys())
        if len(series_names) > 1:
            current_idx = series_names.index(current_series)
            next_idx = (current_idx + 1) % len(series_names)
            next_series = series_names[next_idx]
            state["current_series"] = next_series
            series_info = series_data.get(next_series, {})
            articles = series_info.get("articles", [])

            # 找到第一篇 pending
            for article in articles:
                if article.get("status") == "pending":
                    next_article = article
                    break

            if not next_article:
                print("⚠️  所有系列都已完成！")
                return "AI新知", {
                    "title": "AI 工具精選：提升你的生產力",
                    "keywords": ["AI", "工具", "生產力"],
                    "category": "AI新知"
                }
        else:
            print("⚠️  只有一個系列且已完成，使用預設主題...")
            return "AI新知", {
                "title": "AI 工具精選：提升你的生產力",
                "keywords": ["AI", "工具", "生產力"],
                "category": "AI新知"
            }

    # 組織回傳資料
    topic_data = {
        "title": next_article.get("title", ""),
        "keywords": next_article.get("keywords", ["AI", "技術"]),
        "category": next_article.get("category", "AI新知"),
        "index": next_article.get("index", 1),
        "day": next_article.get("index", 1)
    }

    # 更新系列狀態：下一篇 index
    series_info["next_article"] = next_article["index"] + 1
    state["updated_at"] = datetime.now().isoformat()
    save_state(state)

    return current_series, topic_data

def get_simple_prompt(category, topic):
    """獲取簡化版寫作提示詞（更短，減少 API 問題）"""

    return f"""撰寫一篇關於「{topic}」的技術文章。

要求：
- 使用繁體中文
- 包含：前言、核心概念、實作指南、總結
- 總字數 2000-3000 字
- 提供程式碼範例
- 使用 Markdown 格式

結構：
# {topic}

## 前言
問題背景與本文目標

## 核心概念
技術原理與架構說明

## 實作指南
步驟說明與程式碼範例

## 總結
重點回顧與延伸學習

開始撰寫：
"""

def get_deep_prompt(category, topic):
    """獲取深度寫作提示詞"""

    base_prompt = f"""你是一位資深的 AI 基礎設施技術專家，專精於 OpenClaw 生態系統。

## 寫作任務
撰寫一篇關於「{topic}」的深度技術文章，屬於「{category}」專區。

## 內容要求（必須滿足）

### 1. 技術深度
- 必須解釋核心技術原理，不只是表面介紹
- 必須包含具體的架構圖說明（文字描述）
- 必須提供可執行的程式碼範例
- 必須說明實現細節和設計考量

### 2. 實戰導向
- 提供完整的安裝/配置步驟
- 包含實際的命令行操作
- 提供配置檔案範例
- 說明常見錯誤和解決方案

### 3. 結構要求
```
# 標題

## 前言
- 問題背景
- 本文目標
- 預期收獲

## 核心概念
- 關鍵術語解釋
- 技術原理說明
- 架構概覽

## 實作指南
- 環境準備
- 具體步驟（含程式碼）
- 配置說明
- 測試驗證

## 進階主題
- 性能優化
- 安全考量
- 最佳實踐

## 常見問題
- 至少3個Q&A

## 總結
- 重點回顧
- 延伸學習資源
- 未來展望
```

### 4. 寫作風格
- 使用繁體中文
- 專業但不晦澀
- 每個技術點都要有例子支撐
- 總字數不少於 3000 字

## 輸出格式
直接輸出文章內容，使用 Markdown 格式。標題使用 # 開頭。

開始撰寫：
"""

    return base_prompt

def get_critique_prompt(content):
    """獲取批評者的 prompt（角色 A）"""
    return f"""你是一位嚴格的技術編輯，專門找出技術文章的問題。

請仔細評價以下技術文章，指出具體問題：

評價重點：
1. 技術錯誤 - 是否有錯誤的技術說明？
2. 邏輯漏洞 - 是否有邏輯矛盾或不合理的地方？
3. 寫作問題 - 是否有語法錯誤、用詞不當？
4. 遺漏的內容 - 是否遺漏了重要的技術細節或步驟？
5. 結構問題 - 是否有結構混亂、段落不清？

請直接列出 3-5 個具體問題，不要客氣，也不要優點，只說問題。

文章內容：
{content}

請列出問題："""

def get_improve_prompt(content, critique):
    """獲取修改者的 prompt（角色 B）"""
    return f"""你是一位資深的技術作家，擅長改進技術文章。

根據以下評論，改進文章。請：
1. 針對每個問題進行具體修改
2. 保持文章的技術深度和實用性
3. 使用繁體中文
4. 保持 Markdown 格式

評論內容：
{critique}

原文內容：
{content}

請輸出改進後的完整文章："""

def optimize_article_v2(title, content, max_rounds=3):
    """方案 2：對立角色評價優化
    
    角色 A：批評者（嚴格技術編輯）
    角色 B：修改者（資深技術作家）
    """
    
    print(f"\n{'='*60}")
    print("對立角色評價優化（方案 2）")
    print(f"{'='*60}")
    print(f"🔄 最多 {max_rounds} 輪優化")
    print()
    
    for round_num in range(1, max_rounds + 1):
        print(f"{'─'*60}")
        print(f"第 {round_num}/{max_rounds} 輪")
        print(f"{'─'*60}")
        
        # 角色 A：批評
        print("🔍 角色 A（批評者）正在分析...")
        try:
            critique_prompt = get_critique_prompt(content)
            critique = call_moonshot_via_nodejs(critique_prompt)
            print(f"✅ 批評完成（{len(critique)} 字）")
            print(f"評論摘要：{critique[:150]}...")
        except Exception as e:
            print(f"⚠️  批評失敗：{e}")
            print("跳過此輪，使用當前內容")
            break
        
        # 角色 B：修改
        print("\n✏️  角色 B（修改者）正在改進...")
        try:
            improve_prompt = get_improve_prompt(content, critique)
            improved_content = call_moonshot_via_nodejs(improve_prompt)
            
            # 檢查是否有實際改進
            if len(improved_content) < len(content) * 0.5:
                print("⚠️  改進後內容過短，跳過此輪")
                break
            
            content = improved_content
            print(f"✅ 改進完成（{len(content)} 字）")
            
            # 顯示字數變化
            print(f"字數變化：{len(content)} 字")
            
        except Exception as e:
            print(f"⚠️  改進失敗：{e}")
            print("跳過此輪，使用當前內容")
            break
        
        print()
    
    print(f"{'='*60}")
    print("✅ 對立角色評價優化完成")
    print(f"{'='*60}")
    
    return title, content

def call_moonshot_via_nodejs(prompt):
    """使用 Node.js 呼叫 Moonshot API（繞過 Python requests 問題）"""
    import subprocess
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    nodejs_script = os.path.join(script_dir, "call_moonshot_api.js")
    
    try:
        # 呼叫 Node.js 腳本
        result = subprocess.run(
            ["node", nodejs_script, prompt],
            capture_output=True,
            text=True,
            timeout=180,
            check=True
        )
        
        # 檢查是否有錯誤
        if result.stderr and "ERROR:" in result.stderr:
            raise Exception(result.stderr.strip())
        
        return result.stdout.strip()
    
    except subprocess.CalledProcessError as e:
        raise Exception(f"Node.js 呼叫失敗: {e.stderr}")
    except subprocess.TimeoutExpired:
        raise Exception("API 呼叫超時")

def generate_article(category, topic):
    """生成深度技術文章"""

    # 先嘗試使用深度 prompt
    prompt = get_deep_prompt(category, topic)
    use_simple_prompt = False
    content = None

    # 調用 API（使用 Node.js，含重試機制）
    max_retries = 3
    retry_delay = 5  # 秒

    for attempt in range(max_retries):
        try:
            # 使用 Node.js 呼叫 API
            content = call_moonshot_via_nodejs(prompt)
            break  # 成功，跳出重試循環

        except Exception as e:
            error_msg = str(e)
            
            # 檢查是否是 401 錯誤
            if "401" in error_msg:
                if attempt < max_retries - 1:
                    print(f"⚠️  API 調用失敗 (401)，第 {attempt + 1} 次嘗試，{retry_delay} 秒後重試...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指數退避：5秒 → 10秒 → 20秒
                    continue
                else:
                    # 深度 prompt 全部重試失敗，嘗試簡化版
                    if not use_simple_prompt:
                        print(f"⚠️  深度 prompt 失敗，嘗試使用簡化版 prompt...")
                        prompt = get_simple_prompt(category, topic)
                        use_simple_prompt = True
                        retry_delay = 5  # 重置延遲
                        # 不 continue，讓它跳出循環後使用備用內容
                        break
            else:
                # 其他錯誤
                if attempt < max_retries - 1:
                    print(f"⚠️  API 調用失敗 ({type(e).__name__})，{retry_delay} 秒後重試...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    continue
                else:
                    # 深度 prompt 失敗，嘗試簡化版
                    if not use_simple_prompt:
                        print(f"⚠️  深度 prompt 失敗，嘗試使用簡化版 prompt...")
                        prompt = get_simple_prompt(category, topic)
                        use_simple_prompt = True
                        retry_delay = 5
                        # 不 continue，讓它跳出循環後使用備用內容
                        break

    # 如果全部失敗，使用備用內容
    if content is None:
        print(f"❌ API 調用失敗，使用備用內容")
        return topic, generate_fallback(topic)

    # 解析標題
    lines = content.strip().split('\n')
    title = topic
    for line in lines[:3]:
        if line.startswith('# '):
            title = line[2:].strip()
            break

    # 提取正文
    article_body = '\n'.join(lines[1:] if title != topic else lines).strip()

    return title, article_body

def generate_fallback(topic):
    """備用內容"""
    return f"""# {topic}

## 前言

本文深入探討 {topic} 的技術實現與最佳實踐。

## 核心概念

{topic} 是 OpenClaw 生態系統的重要組成部分...

## 實作指南

### 步驟一：環境準備

確保系統滿足以下要求：
- Python 3.10+
- Node.js 18+
- Docker（可選）

### 步驟二：安裝配置

```bash
pip install openclaw
openclaw init
```

### 步驟三：開發實戰

[詳細實作步驟...]

## 總結

{topic} 為 AI 自動化提供了強大的基礎設施支持...

---

*本文為 AI 自動生成，僅供參考*
"""

def save_draft(title, content, category="AI 技術"):
    """保存草稿"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = "".join(c if c.isalnum() or c in "-_ " else "_" for c in title[:30])
    filename = f"{timestamp}_{safe_title}.md"
    filepath = os.path.join(DRAFT_DIR, filename)

    draft_data = {
        "title": title,
        "category": category,
        "content": content,
        "date": datetime.now().isoformat(),
        "status": "draft"
    }

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(draft_data, f, ensure_ascii=False, indent=2)

    return filepath

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--category', '-c', default='ClawHub',
                       choices=['ClawHub', 'OpenClaw', 'Claude Code'])
    parser.add_argument('--optimize', '-o', action='store_true')
    args = parser.parse_args()

    print("=" * 60)
    print("AI 學院 - 系列文章生成")
    print("=" * 60)

    # 獲取系列主題
    series_name, topic_data = get_series_topic()

    print(f"\n📚 系列：{series_name}")
    print(f"📝 第 {topic_data['day']} 篇")
    print(f"💡 主題：{topic_data['title']}")
    print(f"🏷️  關鍵字：{', '.join(topic_data['keywords'])}")

    # 生成文章
    print("\n⏳ 正在生成深度技術文章...")
    title, content = generate_article(topic_data['category'], topic_data['title'])

    print(f"✅ 標題：{title}")
    print(f"📄 字數：{len(content)} 字")

    # 如果啟用優化，進行對立角色評價
    if args.optimize:
        title, content = optimize_article_v2(title, content, max_rounds=3)
        print(f"\n✅ 優化後字數：{len(content)} 字")
    else:
        print(f"\n⏭️  跳過對立評價優化（未啟用 --optimize）")

    # 保存
    print("\n💾 保存草稿...")
    filepath = save_draft(title, content, topic_data['category'])
    print(f"✅ 已保存：{filepath}")

    # 輸出標題和關鍵字（供腳本使用）
    print(f"\n🔖 OUTPUT_TITLE: {title}")
    print(f"🔖 OUTPUT_KEYWORDS: {','.join(topic_data['keywords'])}")

    print("\n" + "=" * 60)
    print("文章生成完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
