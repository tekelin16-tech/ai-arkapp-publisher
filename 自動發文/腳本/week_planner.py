#!/usr/bin/env python3
"""
AI 學院 - 智慧週主題規劃系統（SEO 優化版）
用途：自動規劃一週主題，優化搜尋引擎排名
"""

import json
import os
import random
from datetime import datetime, timedelta
from pathlib import Path

# 配置
PLAN_FILE = os.path.join(os.path.dirname(__file__), '..', '週主題規劃.json')
TRENDS_FILE = os.path.join(os.path.dirname(__file__), '..', '熱門趨勢.json')

# SEO 優化主題庫 - 依搜尋熱度和關鍵字分類
SEO_TOPICS = {
    "高搜尋量": [
        {"title": "ChatGPT-5 正式發布！功能全解析與使用教學", "keywords": ["ChatGPT-5", "AI聊天", "OpenAI"], "search_volume": "高"},
        {"title": "Claude 4.5 實測：程式開發者的最強AI助手", "keywords": ["Claude", "程式開發", "AI助手"], "search_volume": "高"},
        {"title": "2025年最強AI工具推薦：提升工作效率10倍", "keywords": ["AI工具", "工作效率", "推薦"], "search_volume": "高"},
        {"title": "Midjourney v7 完整教學：AI繪圖從入門到精通", "keywords": ["Midjourney", "AI繪圖", "教學"], "search_volume": "高"},
        {"title": "Perplexity AI 搜尋引擎：取代Google的新選擇？", "keywords": ["Perplexity", "AI搜尋", "Google"], "search_volume": "高"},
    ],
    "教學導向": [
        {"title": "零基礎學習Prompt Engineering：10個實用技巧", "keywords": ["Prompt", "AI教學", "技巧"], "search_volume": "中"},
        {"title": "Python AI開發入門：3小時掌握機器學習基礎", "keywords": ["Python", "機器學習", "入門"], "search_volume": "中"},
        {"title": "AI圖片生成完全指南：Stable Diffusion vs Midjourney", "keywords": ["AI圖片", "Stable Diffusion", "比較"], "search_volume": "中"},
        {"title": "ChatGPT提示詞大全：50個實用指令模板", "keywords": ["ChatGPT", "提示詞", "模板"], "search_volume": "中"},
        {"title": "AI自動化工作流：Zapier + GPT-4 實戰教學", "keywords": ["自動化", "Zapier", "GPT-4"], "search_volume": "中"},
    ],
    "趨勢分析": [
        {"title": "2025年AI產業趨勢預測：這5個領域將爆發成長", "keywords": ["AI趨勢", "2025", "產業分析"], "search_volume": "高"},
        {"title": "Agentic AI 是什麼？下一代人工智慧革命來了", "keywords": ["Agentic AI", "AI代理", "新技術"], "search_volume": "中"},
        {"title": "AI取代工作？這10個職業最危險", "keywords": ["AI取代", "工作", "職業"], "search_volume": "高"},
        {"title": "多模態AI技術解析：看懂GPT-4V的強大之處", "keywords": ["多模態AI", "GPT-4V", "技術"], "search_volume": "中"},
        {"title": "AI投資趨勢：2025年最值得關注的AI股票", "keywords": ["AI投資", "股票", "趨勢"], "search_volume": "中"},
    ],
    "應用案例": [
        {"title": "AI在醫療的應用：從診斷到藥物開發的革命", "keywords": ["AI醫療", "診斷", "應用"], "search_volume": "中"},
        {"title": "智慧製造：AI如何改變工廠生產線", "keywords": ["智慧製造", "AI工業", "自動化"], "search_volume": "中"},
        {"title": "AI客服系統：提升客戶滿意度的秘密武器", "keywords": ["AI客服", "客戶服務", "系統"], "search_volume": "中"},
        {"title": "金融科技AI創新：智慧投資與風險管理", "keywords": ["金融科技", "AI投資", "風險管理"], "search_volume": "中"},
        {"title": "AI內容創作：部落格、影片、社群媒體全自動化", "keywords": ["AI創作", "內容行銷", "自動化"], "search_volume": "中"},
    ],
    "工具比較": [
        {"title": "ChatGPT vs Claude vs Gemini：2025年最強AI助手比較", "keywords": ["AI比較", "ChatGPT", "Claude", "Gemini"], "search_volume": "高"},
        {"title": "免費AI工具推薦：不用花錢也能用的高效工具", "keywords": ["免費AI", "工具推薦", "省錢"], "search_volume": "高"},
        {"title": "AI寫作工具大比拼：Notion AI vs Jasper vs Copy.ai", "keywords": ["AI寫作", "工具比較", "Notion"], "search_volume": "中"},
        {"title": "AI繪圖工具評測：免費版vs付費版哪個值得買？", "keywords": ["AI繪圖", "工具評測", "免費"], "search_volume": "中"},
        {"title": "程式開發AI工具：GitHub Copilot vs Amazon CodeWhisperer", "keywords": ["程式AI", "Copilot", "CodeWhisperer"], "search_volume": "中"},
    ]
}

def get_week_dates(start_date=None):
    """獲取一週的日期（從明天開始）"""
    if start_date is None:
        start_date = datetime.now().date() + timedelta(days=1)
    else:
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    
    return [(start_date + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(7)]

def get_day_of_week(date_str):
    """獲取星期幾（中文）"""
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    date = datetime.strptime(date_str, "%Y-%m-%d")
    return weekdays[date.weekday()]

def calculate_seo_score(topic, used_topics):
    """計算主題的 SEO 分數"""
    score = 0
    
    # 搜尋量加分
    if topic.get('search_volume') == '高':
        score += 30
    elif topic.get('search_volume') == '中':
        score += 20
    
    # 未被使用過加分
    if topic['title'] not in used_topics:
        score += 20
    else:
        score -= 50  # 已使用的扣分
    
    # 關鍵字豐富度加分
    score += len(topic.get('keywords', [])) * 5
    
    return score

def select_optimal_topics(used_topics, count=7):
    """選擇 SEO 最佳的主題組合"""
    all_topics = []
    
    # 收集所有主題
    for category, topics in SEO_TOPICS.items():
        for topic in topics:
            topic['category'] = category
            topic['seo_score'] = calculate_seo_score(topic, used_topics)
            all_topics.append(topic)
    
    # 依 SEO 分數排序
    all_topics.sort(key=lambda x: x['seo_score'], reverse=True)
    
    # 選擇前 count 個，但確保分類多樣性
    selected = []
    used_categories = set()
    
    for topic in all_topics:
        if len(selected) >= count:
            break
        
        # 優先選擇不同分類的主題
        if topic['category'] not in used_categories or len(used_categories) >= 4:
            selected.append(topic)
            used_categories.add(topic['category'])
    
    # 如果不足，隨機補充
    while len(selected) < count:
        remaining = [t for t in all_topics if t not in selected]
        if remaining:
            selected.append(random.choice(remaining))
        else:
            break
    
    # 隨機打亂順序，避免分類連續
    random.shuffle(selected)
    
    return selected[:count]

def generate_week_plan(start_date=None):
    """生成一週 SEO 優化主題規劃"""
    dates = get_week_dates(start_date)
    
    # 載入已使用主題
    data = load_existing_plans()
    used_topics = set(data.get("used_topics", []))
    
    # 選擇最佳主題
    selected_topics = select_optimal_topics(used_topics, 7)
    
    plan = {
        "created_at": datetime.now().isoformat(),
        "week_start": dates[0],
        "week_end": dates[-1],
        "status": "planned",
        "seo_optimized": True,
        "articles": []
    }
    
    for i, date in enumerate(dates):
        topic = selected_topics[i]
        
        plan["articles"].append({
            "day": i + 1,
            "date": date,
            "weekday": get_day_of_week(date),
            "category": topic['category'],
            "title": topic['title'],
            "keywords": topic['keywords'],
            "search_volume": topic.get('search_volume', '中'),
            "seo_score": topic.get('seo_score', 0),
            "status": "pending",
            "image_used": None,
            "published_at": None,
            "wordpress_id": None
        })
        
        used_topics.add(topic['title'])
    
    # 保存規劃
    data["plans"].append(plan)
    data["used_topics"] = list(used_topics)
    
    with open(PLAN_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return plan

def load_existing_plans():
    """載入現有規劃"""
    if os.path.exists(PLAN_FILE):
        with open(PLAN_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"plans": [], "used_topics": []}

def get_today_article():
    """獲取今天的文章規劃"""
    data = load_existing_plans()
    today = datetime.now().strftime("%Y-%m-%d")
    
    for plan in data.get("plans", []):
        if plan.get("status") == "planned":
            for article in plan.get("articles", []):
                if article["date"] == today and article["status"] == "pending":
                    return article
    
    return None

def mark_article_published(date, image_filename, wordpress_id=None):
    """標記文章已發佈"""
    data = load_existing_plans()
    
    for plan in data.get("plans", []):
        for article in plan.get("articles", []):
            if article["date"] == date:
                article["status"] = "published"
                article["published_at"] = datetime.now().isoformat()
                article["image_used"] = image_filename
                if wordpress_id:
                    article["wordpress_id"] = wordpress_id
                
                # 檢查是否整週都完成了
                if all(a["status"] == "published" for a in plan["articles"]):
                    plan["status"] = "completed"
                
                with open(PLAN_FILE, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                return True
    
    return False

def analyze_seo_performance():
    """分析 SEO 成效"""
    data = load_existing_plans()
    
    total_articles = 0
    published_articles = 0
    high_volume_count = 0
    
    for plan in data.get("plans", []):
        for article in plan.get("articles", []):
            total_articles += 1
            if article.get("status") == "published":
                published_articles += 1
            if article.get("search_volume") == "高":
                high_volume_count += 1
    
    return {
        "total_planned": total_articles,
        "total_published": published_articles,
        "high_volume_ratio": f"{high_volume_count/max(total_articles,1)*100:.1f}%",
        "remaining_topics": 60 - len(data.get("used_topics", []))
    }

def display_plan(plan):
    """顯示規劃內容"""
    print("=" * 70)
    print("📅 AI 學院 - SEO 優化週主題規劃")
    print("=" * 70)
    print(f"\n規劃時間: {plan['week_start']} ~ {plan['week_end']}")
    print(f"建立時間: {plan['created_at'][:19]}")
    print(f"SEO優化: {'✅' if plan.get('seo_optimized') else '❌'}")
    print("\n" + "-" * 70)
    
    for article in plan["articles"]:
        status_icon = "⏳" if article["status"] == "pending" else "✅"
        volume_icon = "🔥" if article.get("search_volume") == "高" else "📊"
        print(f"\n{status_icon} 星期{article['weekday']} ({article['date']})")
        print(f"   {volume_icon} {article['title']}")
        print(f"   🏷️  分類: {article['category']}")
        print(f"   🔑 關鍵字: {', '.join(article['keywords'])}")
        print(f"   ⭐ SEO分數: {article.get('seo_score', 0)}")
    
    print("\n" + "=" * 70)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='智慧週主題規劃系統（SEO優化）')
    parser.add_argument('--start', type=str, help='開始日期 (YYYY-MM-DD)，預設明天')
    parser.add_argument('--list', action='store_true', help='列出所有規劃')
    parser.add_argument('--today', action='store_true', help='獲取今天的文章')
    parser.add_argument('--stats', action='store_true', help='顯示 SEO 統計')
    parser.add_argument('--auto', action='store_true', help='自動模式（檢查是否需要新規劃）')
    
    args = parser.parse_args()
    
    if args.list:
        data = load_existing_plans()
        print(f"\n📋 共有 {len(data.get('plans', []))} 個週規劃")
        print(f"📚 已使用主題: {len(data.get('used_topics', []))} 個")
        for i, plan in enumerate(data.get("plans", []), 1):
            status_icon = "✅" if plan["status"] == "completed" else "📅"
            seo_icon = "🔥" if plan.get("seo_optimized") else "📝"
            print(f"\n{seo_icon} {status_icon} 第 {i} 週: {plan['week_start']} ~ {plan['week_end']}")
            published = sum(1 for a in plan["articles"] if a["status"] == "published")
            high_volume = sum(1 for a in plan["articles"] if a.get("search_volume") == "高")
            print(f"   進度: {published}/7 篇 | 高搜尋量: {high_volume}/7 篇")
    
    elif args.today:
        article = get_today_article()
        if article:
            print(f"\n📅 今天 ({article['date']}) 的文章：")
            print(f"   🔥 標題: {article['title']}")
            print(f"   🏷️  分類: {article['category']}")
            print(f"   🔑 關鍵字: {', '.join(article['keywords'])}")
            print(f"   ⭐ SEO分數: {article.get('seo_score', 0)}")
            print(f"   📊 搜尋量: {article.get('search_volume', '中')}")
        else:
            print("\n⚠️  今天沒有規劃的文章")
            print("   建議執行: python3 week_planner.py --auto")
    
    elif args.stats:
        stats = analyze_seo_performance()
        print("\n📊 SEO 成效分析")
        print("=" * 40)
        print(f"總規劃文章: {stats['total_planned']}")
        print(f"已發佈文章: {stats['total_published']}")
        print(f"高搜尋量占比: {stats['high_volume_ratio']}")
        print(f"剩餘可用主題: {stats['remaining_topics']}")
    
    elif args.auto:
        # 自動模式：檢查是否需要新規劃
        data = load_existing_plans()
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 檢查是否有未完成的規劃
        need_new_plan = True
        for plan in data.get("plans", []):
            if plan.get("status") == "planned":
                # 檢查是否還有未來的文章
                for article in plan.get("articles", []):
                    if article["date"] >= today and article["status"] == "pending":
                        need_new_plan = False
                        print(f"✅ 現有規劃仍有效，下一篇: {article['date']}")
                        break
        
        if need_new_plan:
            print("🔄 需要建立新週規劃...")
            plan = generate_week_plan()
            display_plan(plan)
            print(f"\n✅ 已自動建立新規劃")
        
    else:
        # 生成新規劃
        plan = generate_week_plan(args.start)
        display_plan(plan)
        
        stats = analyze_seo_performance()
        print(f"\n📊 SEO 統計:")
        print(f"   剩餘可用主題: {stats['remaining_topics']}/60")
        print(f"   高搜尋量文章: {stats['high_volume_ratio']}")

if __name__ == "__main__":
    main()
