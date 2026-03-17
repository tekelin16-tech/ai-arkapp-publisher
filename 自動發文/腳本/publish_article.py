#!/usr/bin/env python3
"""
AI 學院 - WordPress 發佈模組
用途：將生成的文章發佈到 ai.arkapp.pw（WordPress）
功能：上傳圖片、設定標籤、分類、特色圖片
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime

# WordPress 配置
WP_HOST = "arkcasa@ai.arkapp.pw"
WP_PATH = "/var/www/ai.arkapp.pw"
SSH_KEY = os.path.expanduser("~/Desktop/key/id_ed25519")
SSH_CMD = f"ssh -i {SSH_KEY} -o StrictHostKeyChecking=no {WP_HOST}"

# 專區對應分類（WordPress term_id）
CATEGORY_MAP = {
    "ClawHub": {"name": "ClawHub", "id": 161},
    "OpenClaw": {"name": "OpenClaw", "id": 162},
    "Claude Code": {"name": "Claude Code", "id": 163},
    "OpenClaw 生态": {"name": "OpenClaw", "id": 162},
    "OpenClaw 生態": {"name": "OpenClaw", "id": 162},
    "AI工具": {"name": "AI小工具", "id": 12},
    "AI趨勢": {"name": "Ai 新知", "id": 5},
    "AI教學": {"name": "Ai 教育", "id": 6},
    "AI應用": {"name": "Ai 生活", "id": 13},
    "AI新知": {"name": "Ai 新知", "id": 5},
}

def ssh_run(cmd, timeout=60):
    """在遠端伺服器執行命令"""
    full_cmd = f'{SSH_CMD} "{cmd}"'
    result = subprocess.run(full_cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        print(f"⚠️  SSH 命令失敗: {result.stderr[:200]}")
    return result

def extract_tags_from_content(title, content, category=""):
    """從文章標題和內容自動提取標籤"""
    tags = set()
    
    # 從專區添加基礎標籤
    if "ClawHub" in category or "ClawHub" in title:
        tags.update(["ClawHub", "Skill開發", "AI市場"])
    if "OpenClaw" in category or "OpenClaw" in title:
        tags.update(["OpenClaw", "AI框架", "開源"])
    if "Claude" in category or "Claude" in title:
        tags.update(["Claude Code", "AI開發", "程式設計"])
    
    # 從內容提取關鍵技術詞
    tech_keywords = {
        "Python": "Python",
        "JavaScript": "JavaScript",
        "Docker": "Docker",
        "API": "API",
        "Gateway": "Gateway",
        "Session": "Session",
        "Plugin": "Plugin",
        "Skill": "Skill",
        "YAML": "YAML",
        "Markdown": "Markdown",
        "Git": "Git",
        "npm": "npm",
        "pip": "pip",
        "gRPC": "gRPC",
        "REST": "REST API",
        "LLM": "LLM",
        "GPT": "GPT",
        "Prompt": "Prompt Engineering",
        "RAG": "RAG",
        "Agent": "AI Agent",
        "自動化": "自動化",
        "部署": "部署",
        "安全": "安全性",
        "性能": "性能優化",
        "測試": "測試",
        "架構": "架構設計",
    }
    
    for keyword, tag in tech_keywords.items():
        if keyword.lower() in content.lower() or keyword in title:
            tags.add(tag)
    
    # 限制標籤數量（5-10個）
    tags = list(tags)[:10]
    
    # 確保至少有基礎標籤
    if not tags:
        tags = ["AI", "技術", "教學"]
    
    return tags

def upload_image_to_wp(local_path, filename=None):
    """上傳圖片到 WordPress 媒體庫"""
    if filename is None:
        filename = os.path.basename(local_path)
    
    remote_tmp = f"/tmp/{filename}"
    
    # SCP 上傳圖片
    scp_cmd = f"scp -i {SSH_KEY} -o StrictHostKeyChecking=no {local_path} {WP_HOST}:{remote_tmp}"
    result = subprocess.run(scp_cmd, shell=True, capture_output=True, text=True, timeout=60)
    
    if result.returncode != 0:
        print(f"❌ 圖片上傳失敗: {result.stderr[:200]}")
        return None
    
    # 用 wp-cli 匯入媒體庫
    wp_result = ssh_run(f"cd {WP_PATH} && wp media import {remote_tmp} --porcelain 2>/dev/null")
    
    if wp_result.returncode == 0 and wp_result.stdout.strip():
        attachment_id = wp_result.stdout.strip()
        print(f"✅ 圖片已上傳: ID={attachment_id}")
        
        # 取得圖片 URL
        url_result = ssh_run(f"cd {WP_PATH} && wp post get {attachment_id} --field=guid 2>/dev/null")
        image_url = url_result.stdout.strip() if url_result.returncode == 0 else ""
        
        # 清理暫存
        ssh_run(f"rm -f {remote_tmp}")
        
        return {"id": attachment_id, "url": image_url}
    else:
        print(f"❌ wp media import 失敗")
        return None

def publish_article(title, content, category="AI 新知", tags=None, featured_image_path=None, article_images=None, status="publish"):
    """發佈文章到 WordPress
    
    Args:
        title: 文章標題
        content: Markdown 內容
        category: 分類名稱
        tags: 標籤列表
        featured_image_path: 特色圖片本地路徑
        article_images: 文中配圖列表 [(local_path, filename), ...]
        status: 發佈狀態（publish/draft）
    
    Returns:
        post_id or None
    """
    
    print("=" * 60)
    print("🚀 AI 學院 - WordPress 發佈")
    print("=" * 60)
    
    # 自動提取標籤
    if tags is None:
        tags = extract_tags_from_content(title, content, category)
    
    print(f"\n📝 標題: {title}")
    print(f"📂 分類: {category}")
    print(f"🏷️  標籤: {', '.join(tags)}")
    print(f"📊 狀態: {status}")
    
    # 步驟 1: 上傳文中配圖並替換 URL
    if article_images:
        print(f"\n📸 上傳文中配圖 ({len(article_images)} 張)...")
        for local_path, filename in article_images:
            if os.path.exists(local_path):
                result = upload_image_to_wp(local_path, filename)
                if result and result.get('url'):
                    # 替換文章中的圖片路徑
                    content = content.replace(filename, result['url'])
                    print(f"   ✅ {filename} → {result['url']}")
    
    # 步驟 2: 上傳特色圖片
    featured_id = None
    if featured_image_path and os.path.exists(featured_image_path):
        print(f"\n🖼️  上傳特色圖片...")
        result = upload_image_to_wp(featured_image_path)
        if result:
            featured_id = result['id']
    
    # 步驟 3: 取得分類 ID
    cat_info = CATEGORY_MAP.get(category, {"name": "Ai 新知", "id": 5})
    wp_category = cat_info["name"]
    wp_category_id = cat_info["id"]
    print(f"\n📂 分類: {wp_category} (ID: {wp_category_id})")
    
    # 步驟 4: 確保標籤存在
    print(f"\n🏷️  檢查標籤...")
    for tag in tags:
        tag_result = ssh_run(f"cd {WP_PATH} && wp term get post_tag '{tag}' --field=term_id 2>/dev/null")
        if tag_result.returncode != 0:
            ssh_run(f"cd {WP_PATH} && wp term create post_tag '{tag}' 2>/dev/null")
            print(f"   ✨ 新建標籤: {tag}")
    
    # 步驟 5: 寫入臨時文件（避免命令行特殊字元問題）
    tmp_content = "/tmp/wp_article_content.html"
    
    # 轉換 Markdown → HTML（簡易版）
    html_content = markdown_to_html(content)
    
    # SCP 上傳內容
    with open("/tmp/wp_article_local.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    
    scp_cmd = f"scp -i {SSH_KEY} -o StrictHostKeyChecking=no /tmp/wp_article_local.html {WP_HOST}:{tmp_content}"
    subprocess.run(scp_cmd, shell=True, capture_output=True, timeout=30)
    
    # 步驟 6: 發佈文章
    print(f"\n🚀 發佈文章...")
    
    tags_str = ','.join(f"'{t}'" for t in tags)
    
    safe_title = title.replace("'", "'\\''")
    tags_joined = ",".join(tags)
    wp_cmd = f"cd {WP_PATH} && wp post create {tmp_content} --post_title='{safe_title}' --post_status='{status}' --post_category={wp_category_id} --tags_input='{tags_joined}' --porcelain 2>/dev/null"
    
    result = ssh_run(wp_cmd, timeout=30)
    
    if result.returncode == 0 and result.stdout.strip():
        post_id = result.stdout.strip()
        print(f"\n✅ 文章已發佈！")
        print(f"   Post ID: {post_id}")
        
        # 設定特色圖片
        if featured_id:
            ssh_run(f"cd {WP_PATH} && wp post meta update {post_id} _thumbnail_id {featured_id} 2>/dev/null")
            print(f"   🖼️  特色圖片已設定")
        
        # 取得文章 URL
        url_result = ssh_run(f"cd {WP_PATH} && wp post get {post_id} --field=url 2>/dev/null")
        if url_result.returncode == 0:
            print(f"   🔗 URL: {url_result.stdout.strip()}")
        
        # 清理
        ssh_run(f"rm -f {tmp_content}")
        
        return post_id
    else:
        print(f"\n❌ 發佈失敗: {result.stderr[:200]}")
        return None

def markdown_to_html(md_content):
    """簡易 Markdown → HTML 轉換"""
    html = md_content
    
    # 程式碼區塊
    html = re.sub(r'```(\w+)?\n(.*?)```', lambda m: f'<pre><code class="language-{m.group(1) or ""}">{m.group(2)}</code></pre>', html, flags=re.DOTALL)
    
    # 標題
    html = re.sub(r'^###### (.+)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
    html = re.sub(r'^##### (.+)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
    html = re.sub(r'^#### (.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    
    # 粗體和斜體
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    
    # 圖片
    html = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<figure><img src="\2" alt="\1" style="max-width:100%;border-radius:8px;margin:20px 0;"/><figcaption>\1</figcaption></figure>', html)
    
    # 連結
    html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)
    
    # 列表
    html = re.sub(r'^- (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    
    # 段落
    paragraphs = html.split('\n\n')
    processed = []
    for p in paragraphs:
        p = p.strip()
        if p and not p.startswith('<'):
            p = f'<p>{p}</p>'
        processed.append(p)
    html = '\n\n'.join(processed)
    
    return html

def main():
    import argparse
    parser = argparse.ArgumentParser(description='WordPress 發佈模組')
    parser.add_argument('article', help='文章 Markdown 路徑')
    parser.add_argument('--category', '-c', default='AI 新知')
    parser.add_argument('--tags', '-t', nargs='+', help='自訂標籤')
    parser.add_argument('--featured', '-f', help='特色圖片路徑')
    parser.add_argument('--status', '-s', default='publish', choices=['publish', 'draft'])
    parser.add_argument('--dry-run', action='store_true', help='模擬發佈（不實際執行）')
    args = parser.parse_args()
    
    # 讀取文章（支援 JSON 和 Markdown 格式）
    with open(args.article, 'r', encoding='utf-8') as f:
        raw_content = f.read()

    # 判斷格式並提取
    title = "AI 學院文章"
    content = ""

    # 檢查是否為 JSON 格式（以 { 開頭）
    if raw_content.strip().startswith('{'):
        try:
            article_data = json.loads(raw_content)
            title = article_data.get('title', 'AI 學院文章')
            content = article_data.get('content', '')
            print(f"📄 JSON 格式草稿")
        except json.JSONDecodeError:
            # JSON 解析失敗，當作 Markdown 處理
            content = raw_content
            print(f"📄 Markdown 格式草稿")
    else:
        # Markdown 格式
        content = raw_content
        print(f"📄 Markdown 格式草稿")

        # 提取標題（支援 # H1 和 **粗體** 格式）
        for line in content.split('\n')[:5]:
            line = line.strip()
            if line.startswith('# '):
                title = line.lstrip('#').strip()
                break
            elif line.startswith('**') and line.endswith('**'):
                title = line.strip('*').strip()
                break
    
    if args.dry_run:
        tags = args.tags or extract_tags_from_content(title, content, args.category)
        print("🔍 模擬發佈（Dry Run）")
        print(f"📝 標題: {title}")
        print(f"📂 分類: {args.category}")
        print(f"🏷️  標籤: {', '.join(tags)}")
        print(f"📊 字數: {len(content)}")
        print(f"🖼️  特色圖: {args.featured or '無'}")
        return
    
    post_id = publish_article(
        title=title,
        content=content,
        category=args.category,
        tags=args.tags,
        featured_image_path=args.featured,
        status=args.status
    )
    
    if post_id:
        print(f"\n🎉 發佈成功！Post ID: {post_id}")
    else:
        print(f"\n❌ 發佈失敗")

if __name__ == "__main__":
    main()
