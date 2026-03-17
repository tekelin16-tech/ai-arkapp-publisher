#!/usr/bin/env python3
"""
AI 學院 - 文章圖片插入系統
用途：在文章的章節之間自動插入配圖
"""

import json
import os
import re
import random
import shutil
from datetime import datetime

IMAGE_POOL_DIR = os.path.join(os.path.dirname(__file__), '..', '圖片庫')
USED_FILE = os.path.join(os.path.dirname(__file__), '..', '已使用圖片.json')
RECORD_FILE = os.path.join(os.path.dirname(__file__), '..', '圖片紀錄.json')

def load_used_images():
    """載入已使用圖片清單"""
    if os.path.exists(USED_FILE):
        with open(USED_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_used_images(used):
    """儲存已使用圖片清單"""
    with open(USED_FILE, 'w', encoding='utf-8') as f:
        json.dump(used, f, ensure_ascii=False, indent=2)

def get_image_topic(filename):
    """從紀錄中獲取圖片主題"""
    if os.path.exists(RECORD_FILE):
        with open(RECORD_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for img in data.get('images', []):
            if img['filename'] == filename:
                return img.get('topic', '')
    return ''

def select_images(count=4):
    """從圖片庫選擇未使用的圖片"""
    used = load_used_images()
    
    all_images = sorted([f for f in os.listdir(IMAGE_POOL_DIR) if f.endswith('.png')])
    available = [f for f in all_images if f not in used]
    
    if len(available) < count:
        print(f"⚠️  可用圖片不足（剩 {len(available)} 張），重置已使用清單")
        used = []
        available = all_images
    
    selected = random.sample(available, min(count, len(available)))
    
    # 記錄已使用
    used.extend(selected)
    save_used_images(used)
    
    return selected

def copy_images_to_upload_dir(images, upload_dir):
    """複製圖片到上傳目錄"""
    os.makedirs(upload_dir, exist_ok=True)
    copied = []
    for img in images:
        src = os.path.join(IMAGE_POOL_DIR, img)
        dst = os.path.join(upload_dir, img)
        shutil.copy2(src, dst)
        copied.append(dst)
    return copied

def insert_images_into_article(content, images, image_base_url=""):
    """在文章章節之間插入圖片
    
    Args:
        content: Markdown 文章內容
        images: 圖片檔案名稱列表
        image_base_url: 圖片的 URL 前綴（WordPress 媒體庫路徑）
    
    Returns:
        插入圖片後的文章內容
    """
    
    # 找到所有 ## 標題的位置
    lines = content.split('\n')
    h2_positions = []
    
    for i, line in enumerate(lines):
        if line.startswith('## ') and i > 0:  # 跳過第一個標題
            h2_positions.append(i)
    
    if not h2_positions or not images:
        return content
    
    # 計算插入點（均勻分佈在章節之間）
    # 在每個 ## 標題前插入圖片
    step = max(1, len(h2_positions) // len(images))
    insert_positions = h2_positions[::step][:len(images)]
    
    # 生成圖片 Markdown
    image_captions = [
        "▲ AI 技術架構示意圖",
        "▲ 開發流程概覽",
        "▲ 系統架構圖解",
        "▲ 技術實作示意",
        "▲ 進階功能展示",
        "▲ 實戰案例分析",
    ]
    
    # 從後往前插入（避免位置偏移）
    result_lines = lines.copy()
    for idx, (pos, img) in enumerate(reversed(list(zip(insert_positions, images)))):
        if image_base_url:
            img_url = f"{image_base_url}/{img}"
        else:
            img_url = img
        
        caption = image_captions[idx % len(image_captions)]
        topic = get_image_topic(img)
        if topic:
            caption = f"▲ {topic}"
        
        img_md = f"\n![{caption}]({img_url})\n*{caption}*\n"
        result_lines.insert(pos, img_md)
    
    return '\n'.join(result_lines)

def process_article_with_images(article_path, output_path=None, image_count=4, image_base_url="", upload_dir=None):
    """處理文章：選圖 + 插入
    
    Args:
        article_path: 文章 Markdown 路徑
        output_path: 輸出路徑（None 則覆蓋原檔）
        image_count: 插入圖片數量（預設 4）
        image_base_url: WordPress 圖片 URL 前綴
        upload_dir: 圖片複製目標目錄
    
    Returns:
        (output_path, selected_images)
    """
    
    # 讀取文章
    with open(article_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 選擇圖片
    images = select_images(image_count)
    print(f"📸 已選擇 {len(images)} 張圖片:")
    for img in images:
        topic = get_image_topic(img)
        print(f"   • {img} ({topic})")
    
    # 複製圖片到上傳目錄
    if upload_dir:
        copied = copy_images_to_upload_dir(images, upload_dir)
        print(f"📁 圖片已複製到: {upload_dir}")
    
    # 插入圖片
    new_content = insert_images_into_article(content, images, image_base_url)
    
    # 儲存
    if output_path is None:
        output_path = article_path
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"✅ 文章已更新: {output_path}")
    print(f"📊 插入 {len(images)} 張圖片")
    
    return output_path, images

def main():
    import argparse
    parser = argparse.ArgumentParser(description='文章圖片插入系統')
    parser.add_argument('article', help='文章 Markdown 路徑')
    parser.add_argument('--count', '-n', type=int, default=4, help='插入圖片數量')
    parser.add_argument('--output', '-o', help='輸出路徑')
    parser.add_argument('--base-url', default='', help='圖片 URL 前綴')
    parser.add_argument('--upload-dir', help='圖片複製目標')
    args = parser.parse_args()
    
    process_article_with_images(
        args.article,
        args.output,
        args.count,
        args.base_url,
        args.upload_dir
    )

if __name__ == "__main__":
    main()
