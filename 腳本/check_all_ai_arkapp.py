#!/usr/bin/env python3
import requests
import re
from urllib.parse import unquote

# 所有文章連結（第 1、2 頁）
article_urls = [
    # 第 1 頁
    "https://ai.arkapp.pw/最強代碼審查工具：coderabbit-ai-軟體開發團隊必備/",
    "https://ai.arkapp.pw/frvr-ai來了，人人皆可遊戲創作的未來/",
    "https://ai.arkapp.pw/copilot-ai助理幫你提高50%生產力，現代辦公的新助手/",
    "https://ai.arkapp.pw/copilot-pro還是chatgpt-plus，選擇更適合你的ai工具/",
    "https://ai.arkapp.pw/character-ai機器人：從歷史名人到虛構角色的對話/",
    "https://ai.arkapp.pw/5個超實用日常ai工具，讓工作事半功倍/",
    "https://ai.arkapp.pw/ai加持，寫作不再是難事：speedwrite讓您輕鬆享受高品質內容的樂趣/",
    "https://ai.arkapp.pw/多語言與文化背景支持：gemini將成為全球學生的學習夥伴/",
    "https://ai.arkapp.pw/2024年5個實用ai藝術生成工具/",

    # 第 2 頁
    "https://ai.arkapp.pw/提升開發效率：6款coding-ai工具精選介紹！/",
    "https://ai.arkapp.pw/免費ai繪圖工具craiyon簡單教學/",
    "https://ai.arkapp.pw/「設計新世代」：5款ai工具助你成為圖像設計大師/",
    "https://ai.arkapp.pw/ai影片工具genmo簡化創作：3步驟輕鬆上手指南/",
    "https://ai.arkapp.pw/5個ai工具介紹-寫作和內容創作/",
    "https://ai.arkapp.pw/ai語音怎麼用？5步驟掌握murf輕鬆搞定/",
    "https://ai.arkapp.pw/nvidia-ceo黃仁勳也愛用！結合ai的搜尋引擎perplexity是什麼/",
    "https://ai.arkapp.pw/告別剪接疲勞：pictory為你節省時間與心力/",
    "https://ai.arkapp.pw/runway-ai入門指南：輕鬆創作你的第一部ai影片/",
]

def check_article_images(url):
    """檢查文章是否有圖片"""
    try:
        # Decode URL
        decoded_url = unquote(url)

        response = requests.get(decoded_url, timeout=10)
        if response.status_code != 200:
            return {"url": decoded_url, "status": f"HTTP {response.status_code}", "has_images": False, "image_count": 0}

        html = response.text

        # 找出標題
        title = re.search(r'<title>([^<]+)</title>', html)
        title = title.group(1) if title else "無標題"

        # 找出所有 <img> 標籤
        img_tags = re.findall(r'<img[^>]+>', html, re.IGNORECASE)
        # 找出 content 圖片
        wp_images = re.findall(r'wp-content/uploads/[^"\']+', html)

        # 排除小圖（圖標、縮略圖）
        large_images = [img for img in wp_images if '-150x150' not in img and '-100x100' not in img and '-32x32' not in img and '-192x192' not in img]

        has_images = len(large_images) > 0
        image_count = len(large_images)

        return {
            "title": title,
            "url": decoded_url,
            "has_images": has_images,
            "image_count": image_count,
            "status": None
        }

    except Exception as e:
        return {"url": unquote(url), "status": f"Error: {str(e)}", "has_images": False, "image_count": 0}

# 檢查所有文章
print("🔍 檢查 ai.arkapp.pw 文章是否有圖片\n")
print("=" * 100)

results = []
for i, url in enumerate(article_urls, 1):
    result = check_article_images(url)
    results.append(result)

    title = result.get("title", "無標題")
    status = result.get("status", None)
    has_images = result.get("has_images", False)
    count = result.get("image_count", 0)

    if status:
        print(f"{i:2d}. ⚠️  {status} - {title[:50]}...")
    elif has_images:
        print(f"{i:2d}. ✅ 有圖片 ({count:2d} 張) - {title}")
    else:
        print(f"{i:2d}. ❌ 無圖片         - {title}")

print("=" * 100)

# 統計
valid_results = [r for r in results if not r.get("status")]
with_images = [r for r in valid_results if r.get("has_images", False)]
without_images = [r for r in valid_results if not r.get("has_images", False)]

print(f"\n📊 統計結果：")
print(f"  有效文章：{len(valid_results)} 篇")
print(f"  有圖片：{len(with_images)} 篇")
print(f"  無圖片：{len(without_images)} 篇")

if without_images:
    print(f"\n📝 需要生成圖片的文章：")
    for i, article in enumerate(without_images, 1):
        title = article.get("title", "無標題")
        url = article.get("url", "")
        print(f"  {i}. {title}")
        print(f"     URL: {url}\n")
elif with_images:
    print(f"\n✅ 所有文章都有圖片！")
    print(f"   圖片數量統計：")
    for article in with_images:
        title = article.get("title", "")
        count = article.get("image_count", 0)
        print(f"   • {title}: {count} 張圖片")
