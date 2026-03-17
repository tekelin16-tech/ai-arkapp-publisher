#!/usr/bin/env python3
"""
AI 學院 - 批量上傳精選圖片
用途：為已發佈的文章批量上傳特色圖片
"""

import json
import os
import subprocess
import sys
from pathlib import Path

# WordPress 配置
WP_HOST = "arkcasa@ai.arkapp.pw"
WP_PATH = "/var/www/ai.arkapp.pw"
SSH_KEY = os.path.expanduser("~/Desktop/key/id_ed25519")

# ClawHub 系列文章配置
CLAWHUB_ARTICLES = [
    {"index": 1, "post_id": 8517, "title": "OpenClaw Skill 開發完整指南：從構思到上架"},
    {"index": 2, "post_id": 8527, "title": "OpenClaw Skill 測試與優化：確保穩定運行"},
    {"index": 3, "post_id": 8528, "title": "記憶、Webhook 與整合：進階 Skill 開發"},
    {"index": 4, "post_id": 8529, "title": "企業級 Skills 開發：安全、權限與版本控制"},
    {"index": 5, "post_id": 8544, "title": "Skill 商業化與 ClawHub 上架流程"},
    {"index": 6, "post_id": 8547, "title": "Skill 最佳實踐：讓用戶愛上你的作品"},
    {"index": 7, "post_id": 8548, "title": "OpenClaw Skills 生態未來展望"},
]

# 對應圖片（根據自動發文腳本中選擇的圖片）
ARTICLE_IMAGES = {
    8517: "batch_078_1078.png",
    8527: "batch_057_1057.png",
    8528: "batch_063_1063.png",
    8529: "batch_061_1061.png",
    8544: "batch_082_1082.png",
    8547: "batch_067_1067.png",
    8548: "batch_048_1048.png",
}

def ssh_run(cmd, timeout=60, silent=False):
    """在遠端伺服器執行命令"""
    full_cmd = f'ssh -i {SSH_KEY} -o StrictHostKeyChecking=no {WP_HOST} "{cmd}"'
    result = subprocess.run(full_cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0 and not silent:
        print(f"⚠️  SSH 命令失敗: {result.stderr[:200]}")
    return result

def upload_image_to_wp(local_path, filename):
    """上傳圖片到 WordPress 媒體庫"""
    remote_tmp = f"/tmp/{filename}"

    print(f"📤 上傳 {filename}...")

    # SCP 上傳圖片
    scp_cmd = f"scp -i {SSH_KEY} -o StrictHostKeyChecking=no {local_path} {WP_HOST}:{remote_tmp}"
    result = subprocess.run(scp_cmd, shell=True, capture_output=True, text=True, timeout=60)

    if result.returncode != 0:
        print(f"❌ SCP 上傳失敗: {result.stderr[:200]}")
        return None

    # 用 wp-cli 匯入媒體庫（使用 --title 參數設定標題）
    wp_result = ssh_run(
        f"cd {WP_PATH} && wp media import {remote_tmp} --porcelain --title='{filename}' 2>&1",
        timeout=30
    )

    if wp_result.returncode == 0 and wp_result.stdout.strip():
        attachment_id = wp_result.stdout.strip()
        print(f"✅ 圖片已上傳: ID={attachment_id}")

        # 清理暫存
        ssh_run(f"rm -f {remote_tmp}", silent=True)

        return attachment_id
    else:
        print(f"❌ wp media import 失敗")
        print(f"   stdout: {wp_result.stdout[:200]}")
        print(f"   stderr: {wp_result.stderr[:200]}")
        return None

def set_featured_image(post_id, media_id):
    """設定文章的特色圖片"""
    print(f"🔗 設定特色圖片: Post {post_id} ← Media {media_id}")

    result = ssh_run(
        f"cd {WP_PATH} && wp post meta update {post_id} '_thumbnail_id' '{media_id}' 2>&1",
        timeout=30
    )

    if result.returncode == 0:
        print(f"✅ 特色圖片已設定")
        return True
    else:
        print(f"❌ 特色圖片設定失敗")
        return False

def check_thumbnail_id(post_id):
    """檢查文章是否已有特色圖片"""
    result = ssh_run(
        f"cd {WP_PATH} && wp post get {post_id} --field=thumbnail_id 2>/dev/null",
        silent=True
    )
    return result.stdout.strip() if result.returncode == 0 else None

def upload_all_featured_images():
    """為所有 ClawHub 文章上傳精選圖片"""

    print("="*70)
    print("🖼️  AI 學院 - 批量上傳精選圖片")
    print("="*70)
    print()

    image_library = Path(os.path.dirname(__file__), "..", "圖片庫")

    if not image_library.exists():
        print(f"❌ 圖片庫不存在: {image_library}")
        return

    results = {
        "success": [],
        "skipped": [],
        "failed": []
    }

    for article in CLAWHUB_ARTICLES:
        post_id = article["post_id"]
        title = article["title"]

        print(f"\n{'='*70}")
        print(f"第 {article['index']} 篇: {title}")
        print(f"Post ID: {post_id}")
        print(f"{'='*70}")

        # 檢查是否已有特色圖片
        existing_thumbnail = check_thumbnail_id(post_id)
        if existing_thumbnail:
            print(f"⏭️  已有特色圖片 (ID: {existing_thumbnail})，跳過")
            results["skipped"].append(post_id)
            continue

        # 取得對應圖片
        image_filename = ARTICLE_IMAGES.get(post_id)
        if not image_filename:
            print(f"⚠️  未配置對應圖片，跳過")
            results["skipped"].append(post_id)
            continue

        local_path = image_library / image_filename
        if not local_path.exists():
            print(f"❌ 圖片不存在: {local_path}")
            results["failed"].append(post_id)
            continue

        # 上傳圖片
        media_id = upload_image_to_wp(str(local_path), image_filename)
        if not media_id:
            results["failed"].append(post_id)
            continue

        # 設定特色圖片
        if set_featured_image(post_id, media_id):
            results["success"].append(post_id)
        else:
            results["failed"].append(post_id)

    print(f"\n{'='*70}")
    print("📊 上傳結果")
    print(f"{'='*70}")
    print(f"✅ 成功: {len(results['success'])} 篇")
    print(f"⏭️  跳過: {len(results['skipped'])} 篇")
    print(f"❌ 失敗: {len(results['failed'])} 篇")

    if results['success']:
        print(f"\n✅ 成功上傳的文章 ID: {', '.join(map(str, results['success']))}")
    if results['failed']:
        print(f"\n❌ 失敗的文章 ID: {', '.join(map(str, results['failed']))}")

    return results

def main():
    import argparse

    parser = argparse.ArgumentParser(description='批量上傳精選圖片')
    parser.add_argument('--dry-run', action='store_true', help='模擬執行，不實際上傳')
    parser.add_argument('--check', action='store_true', help='檢查所有文章的特色圖片狀態')
    parser.add_argument('--post-id', type=int, help='只上傳指定文章的圖片')

    args = parser.parse_args()

    if args.check:
        # 檢查模式
        print("="*70)
        print("🔍 檢查特色圖片狀態")
        print("="*70)
        print()

        for article in CLAWHUB_ARTICLES:
            post_id = article["post_id"]
            thumbnail_id = check_thumbnail_id(post_id)
            image_filename = ARTICLE_IMAGES.get(post_id, "未配置")

            status = "✅" if thumbnail_id else "❌"
            thumbnail_info = f"(ID: {thumbnail_id})" if thumbnail_id else "(無)"
            print(f"{status} Post {post_id}: {article['title'][:50]}")
            print(f"   特色圖片: {thumbnail_info}")
            print(f"   對應圖片: {image_filename}")
            print()

    elif args.post_id:
        # 單篇文章模式
        article = next((a for a in CLAWHUB_ARTICLES if a["post_id"] == args.post_id), None)
        if not article:
            print(f"❌ 找不到 Post ID {args.post_id}")
            return

        print(f"只處理第 {article['index']} 篇 (Post ID: {args.post_id})")

        # 直接處理這篇文章
        print(f"\n{'='*70}")
        print(f"第 {article['index']} 篇: {article['title']}")
        print(f"Post ID: {article['post_id']}")
        print(f"{'='*70}")

        # 檢查是否已有特色圖片
        existing_thumbnail = check_thumbnail_id(article['post_id'])
        if existing_thumbnail:
            print(f"⏭️  已有特色圖片 (ID: {existing_thumbnail})，跳過")
            return

        # 取得對應圖片
        image_filename = ARTICLE_IMAGES.get(article['post_id'])
        if not image_filename:
            print(f"⚠️  未配置對應圖片")
            return

        image_library = Path(os.path.dirname(__file__), "..", "圖片庫")
        local_path = image_library / image_filename
        if not local_path.exists():
            print(f"❌ 圖片不存在: {local_path}")
            return

        # 上傳圖片
        media_id = upload_image_to_wp(str(local_path), image_filename)
        if media_id:
            set_featured_image(article['post_id'], media_id)

    elif args.dry_run:
        # 模擬模式
        print("="*70)
        print("🔍 模擬執行（不實際上傳）")
        print("="*70)
        print()

        for article in CLAWHUB_ARTICLES:
            post_id = article["post_id"]
            thumbnail_id = check_thumbnail_id(post_id)
            image_filename = ARTICLE_IMAGES.get(post_id)
            image_path = Path(os.path.dirname(__file__), "..", "圖片庫", image_filename)

            print(f"\nPost {post_id}: {article['title'][:50]}")
            print(f"   特色圖片: {'已有' if thumbnail_id else '無'}")
            print(f"   本地圖片: {image_filename} {'✅' if image_path.exists() else '❌'}")

            if not thumbnail_id and image_path.exists():
                print(f"   → 將上傳: {image_path}")

    else:
        # 正常執行
        upload_all_featured_images()

if __name__ == "__main__":
    main()
