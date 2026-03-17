#!/usr/bin/env python3
import requests
import re
from urllib.parse import unquote

# 第 3 頁文章
article_urls = [
    "https://ai.arkapp.pw/7個ai工具幫助老師提升教學效率和質量/",
    "https://ai.arkapp.pw/解鎖音樂創作的無限可能：suno音樂生成器/",
    "https://ai.arkapp.pw/gamma-ai-如何讓你的簡報脫穎而出：打造引人入勝的簡報/",
    "https://ai.arkapp.pw/chatgpt又有新功能？如何利用dall-e-3編輯ai生成圖像？/",
    "https://ai.arkapp.pw/怎樣通過gemini找到靈感和創意點子？/",
]

def check_article_images(url):
    """檢查文章是否有圖片"""
    try:
        decoded_url = unquote(url)
        response = requests.get(decoded_url, timeout=10)
        if response.status_code != 200:
            return {"url": decoded_url, "status": f"HTTP {response.status_code}", "has_images": False, "image_count": 0}

        html = response.text
        title = re.search(r'<title>([^<]+)</title>', html)
        title = title.group(1) if title else "無標題"

        img_tags = re.findall(r'<img[^>]+>', html, re.IGNORECASE)
        wp_images = re.findall(r'wp-content/uploads/[^"\']+', html)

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

# 檢查第 3 頁文章
print("🔍 檢查 ai.arkapp.pw 第 3 頁文章\n")
print("=" * 100)

results = []
for url in article_urls:
    result = check_article_images(url)
    results.append(result)

    title = result.get("title", "無標題")
    status = result.get("status", None)
    has_images = result.get("has_images", False)
    count = result.get("image_count", 0)

    if status:
        print(f"⚠️  {status} - {title[:50]}...")
    elif has_images:
        print(f"✅ 有圖片 ({count:2d} 張) - {title}")
    else:
        print(f"❌ 無圖片         - {title}")

print("=" * 100)

# 統計
valid_results = [r for r in results if not r.get("status")]
with_images = [r for r in valid_results if r.get("has_images", False)]
without_images = [r for r in valid_results if not r.get("has_images", False)]

print(f"\n📊 第 3 頁統計：")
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
