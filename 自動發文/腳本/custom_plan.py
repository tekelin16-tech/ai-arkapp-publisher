#!/usr/bin/env python3
"""
AI 學院 - 自定義主題規劃系統
用途：讓 Ocean 直接指定一週 7 篇主題
"""

import json
import os
from datetime import datetime, timedelta

PLAN_FILE = os.path.join(os.path.dirname(__file__), '..', '週主題規劃.json')

def get_week_dates(start_date=None):
    """獲取一週日期"""
    if start_date is None:
        start_date = datetime.now().date() + timedelta(days=1)
    else:
        from datetime import datetime as dt
        start_date = dt.strptime(start_date, "%Y-%m-%d").date()
    
    return [(start_date + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(7)]

def get_day_of_week(date_str):
    """獲取星期幾"""
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    from datetime import datetime as dt
    date = dt.strptime(date_str, "%Y-%m-%d")
    return weekdays[date.weekday()]

def create_custom_plan(topics, start_date=None):
    """建立自定義規劃"""
    if len(topics) != 7:
        print(f"⚠️  警告：主題數量是 {len(topics)}，建議提供 7 個主題")
    
    dates = get_week_dates(start_date)
    
    plan = {
        "created_at": datetime.now().isoformat(),
        "week_start": dates[0],
        "week_end": dates[-1],
        "status": "planned",
        "custom": True,
        "articles": []
    }
    
    for i, date in enumerate(dates):
        if i < len(topics):
            topic = topics[i]
            # 自動分類
            category = auto_categorize(topic)
        else:
            topic = "AI新知分享"
            category = "其他"
        
        plan["articles"].append({
            "day": i + 1,
            "date": date,
            "weekday": get_day_of_week(date),
            "category": category,
            "title": topic,
            "keywords": extract_keywords(topic),
            "status": "pending",
            "image_used": None,
            "published_at": None
        })
    
    # 保存
    data = load_plans()
    data["plans"].append(plan)
    
    with open(PLAN_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return plan

def auto_categorize(topic):
    """自動分類主題"""
    topic_lower = topic.lower()
    
    if any(k in topic_lower for k in ["chatgpt", "claude", "gemini", "工具", "軟體", "app"]):
        return "AI工具"
    elif any(k in topic_lower for k in ["教學", "入門", "學習", "教程", "how to", "指南"]):
        return "AI教學"
    elif any(k in topic_lower for k in ["趨勢", "未來", "預測", "2025", "產業", "分析"]):
        return "AI趨勢"
    elif any(k in topic_lower for k in ["應用", "案例", "實戰", "商業", "行業"]):
        return "AI應用"
    elif any(k in topic_lower for k in ["比較", "vs", "對比", "評測"]):
        return "工具比較"
    else:
        return "AI新知"

def extract_keywords(topic):
    """提取關鍵字"""
    # 簡單關鍵字提取
    common_keywords = ["AI", "ChatGPT", "Claude", "教學", "工具", "趨勢", "應用"]
    found = []
    for kw in common_keywords:
        if kw.lower() in topic.lower() or kw in topic:
            found.append(kw)
    return found if found else ["AI", "科技"]

def load_plans():
    """載入規劃"""
    if os.path.exists(PLAN_FILE):
        with open(PLAN_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"plans": []}

def display_plan(plan):
    """顯示規劃"""
    print("\n" + "=" * 70)
    print("📅 AI 學院 - 自定義週主題規劃")
    print("=" * 70)
    print(f"\n規劃時間: {plan['week_start']} ~ {plan['week_end']}")
    print(f"建立時間: {plan['created_at'][:19]}")
    print("\n" + "-" * 70)
    
    for article in plan["articles"]:
        print(f"\n星期{article['weekday']} ({article['date']})")
        print(f"  📝 {article['title']}")
        print(f"  🏷️  {article['category']}")

def interactive_mode():
    """互動式輸入主題"""
    print("\n" + "=" * 70)
    print("📝 AI 學院 - 自定義主題規劃")
    print("=" * 70)
    print("\n請輸入本週 7 天的主題（每天一個）：\n")
    
    topics = []
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    
    for i, day in enumerate(weekdays, 1):
        topic = input(f"星期{day} 的主題: ").strip()
        if topic:
            topics.append(topic)
        else:
            print(f"  ⚠️  星期{day} 未輸入主題，使用預設")
            topics.append(f"AI新知分享 - 第{i}天")
    
    print("\n" + "-" * 70)
    print("📋 確認主題：")
    for i, (day, topic) in enumerate(zip(weekdays, topics), 1):
        print(f"  星期{day}: {topic}")
    
    confirm = input("\n確認建立規劃？(y/n): ").strip().lower()
    
    if confirm == 'y':
        plan = create_custom_plan(topics)
        print("\n✅ 規劃已建立！")
        display_plan(plan)
    else:
        print("\n❌ 已取消")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='自定義週主題規劃')
    parser.add_argument('--interactive', '-i', action='store_true', help='互動式輸入')
    parser.add_argument('--file', '-f', type=str, help='從檔案讀取主題（每行一個）')
    parser.add_argument('--start', type=str, help='開始日期 (YYYY-MM-DD)')
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    elif args.file:
        # 從檔案讀取
        with open(args.file, 'r', encoding='utf-8') as f:
            topics = [line.strip() for line in f if line.strip()]
        plan = create_custom_plan(topics, args.start)
        print("✅ 規劃已建立！")
        display_plan(plan)
    else:
        print("\n使用方法：")
        print("  1. 互動式輸入：python3 custom_plan.py --interactive")
        print("  2. 從檔案讀取：python3 custom_plan.py --file topics.txt")
        print("\n或者直接在對話中告訴我 7 個主題！")

if __name__ == "__main__":
    main()
