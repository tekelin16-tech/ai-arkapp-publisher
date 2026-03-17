#!/bin/bash
# AI 學院自動發文系統 - 主執行腳本（使用圖片庫版本）
# 用途：生成文章 → 從圖片庫選擇未使用圖片 → 發佈到 WordPress
# 排程：每天晚上 9:00

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/../日誌"
IMAGE_LIB_DIR="$SCRIPT_DIR/../圖片庫"
USED_IMAGES_FILE="$SCRIPT_DIR/../已使用圖片.json"
DATE=$(date +%Y%m%d_%H%M%S)
LOG_FILE="$LOG_DIR/auto_publisher_$DATE.log"

mkdir -p "$LOG_DIR"

echo "==============================================" | tee -a "$LOG_FILE"
echo "AI 學院自動發文系統開始執行" | tee -a "$LOG_FILE"
echo "時間：$(date)" | tee -a "$LOG_FILE"
echo "==============================================" | tee -a "$LOG_FILE"

# 初始化已使用圖片記錄
if [ ! -f "$USED_IMAGES_FILE" ]; then
    echo "[]" > "$USED_IMAGES_FILE"
    echo "📝 初始化已使用圖片記錄" | tee -a "$LOG_FILE"
fi

# 步驟 1：獲取今天主題並生成文章（啟用對立評價優化）
echo -e "\n[步驟 1/3] 獲取今天主題並生成文章（3-5輪對立評價優化）..." | tee -a "$LOG_FILE"

# 先獲取今天的主題
TODAY_TOPIC=$(python3 "$SCRIPT_DIR/week_planner.py" --today 2>/dev/null | grep "標題:" | cut -d':' -f2 | xargs)

if [ -z "$TODAY_TOPIC" ]; then
    echo "⚠️  今天沒有規劃的主題，使用預設主題生成..." | tee -a "$LOG_FILE"
    # 使用系列文章模式
    python3 "$SCRIPT_DIR/generate_article.py" --optimize 2>&1 | tee -a "$LOG_FILE"
else
    echo "📋 今天主題: $TODAY_TOPIC" | tee -a "$LOG_FILE"
    # 使用系列文章模式
    python3 "$SCRIPT_DIR/generate_article.py" --optimize 2>&1 | tee -a "$LOG_FILE"
fi

if [ $? -ne 0 ]; then
    echo "❌ 文章生成失敗！" | tee -a "$LOG_FILE"
    exit 1
fi

echo "✅ 文章生成完成！" | tee -a "$LOG_FILE"

# 步驟 1.5：在文章中插入圖片
echo -e "\n[步驟 1.5] 在文章中間插入配圖（4張）..." | tee -a "$LOG_FILE"

# 找到最新生成的草稿
LATEST_DRAFT=$(ls -t "$SCRIPT_DIR/../草稿/"*.md 2>/dev/null | head -1)
if [ -n "$LATEST_DRAFT" ]; then
    python3 "$SCRIPT_DIR/insert_images.py" "$LATEST_DRAFT" --count 2 2>&1 | tee -a "$LOG_FILE"
    echo "✅ 圖片已插入文章中！" | tee -a "$LOG_FILE"
else
    echo "⚠️  找不到草稿檔案" | tee -a "$LOG_FILE"
fi

# 步驟 2：從圖片庫選擇封面圖片
echo -e "\n[步驟 2/3] 從圖片庫選擇封面圖片..." | tee -a "$LOG_FILE"

# 使用 Python 選擇未使用圖片
python3 << EOF 2>&1 | tee -a "$LOG_FILE"
import json
import os
import random
from datetime import datetime

image_lib_dir = "$IMAGE_LIB_DIR"
used_images_file = "$USED_IMAGES_FILE"
draft_dir = "$SCRIPT_DIR/../草稿"

# 載入已使用圖片
with open(used_images_file, 'r') as f:
    used_images = json.load(f)

# 獲取所有可用圖片
all_images = [f for f in os.listdir(image_lib_dir) if f.endswith('.png')]

# 處理兩種格式：字串陣列或物件陣列
used_filenames = set()
if isinstance(used_images, list):
    if used_images and isinstance(used_images[0], dict):
        # 物件陣列格式：[{'filename': 'xxx.png', ...}, ...]
        used_filenames = {img.get('filename', '') for img in used_images}
    else:
        # 字串陣列格式：['xxx.png', ...]
        used_filenames = set(used_images)
elif isinstance(used_images, list):
    # 空陣列，當成字串陣列處理
    used_filenames = set()

# 找出未使用圖片
available_images = [img for img in all_images if img not in used_filenames]

if not available_images:
    print("⚠️  圖片庫已用完！需要重新生成圖片庫。")
    exit(1)

# 隨機選擇一張
selected = random.choice(available_images)
print(f"🎲 隨機選擇圖片: {selected}")

# 獲取圖片主題（從圖片紀錄）
record_file = "$SCRIPT_DIR/../圖片紀錄.json"
with open(record_file, 'r') as f:
    records = json.load(f)

topic = "AI 主題圖片"
for img_record in records.get('images', []):
    if img_record['filename'] == selected:
        topic = img_record.get('topic', topic)
        break

print(f"📋 圖片主題: {topic}")

# 複製圖片到草稿目錄並更新草稿
selected_path = os.path.join(image_lib_dir, selected)
import shutil
draft_files = [f for f in os.listdir(draft_dir) if f.endswith('.md')]
if draft_files:
    # 找最新草稿
    latest_draft = sorted(draft_files)[-1]
    draft_path = os.path.join(draft_dir, latest_draft)
    
    with open(draft_path, 'r') as f:
        draft = json.load(f)
    
    # 更新草稿，使用圖片庫圖片
    draft['image_url'] = selected_path
    draft['image_generated'] = True
    draft['image_from_library'] = True
    draft['image_filename'] = selected
    draft['image_topic'] = topic
    draft['image_selected_at'] = datetime.now().isoformat()
    
    with open(draft_path, 'w') as f:
        json.dump(draft, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已更新草稿: {latest_draft}")
    print(f"📁 圖片路徑: {selected_path}")

    # 記錄已使用（根據當前格式）
    if used_images and isinstance(used_images[0], dict):
        # 物件陣列格式：加入完整物件
        used_images.append({
            'filename': selected,
            'topic': topic,
            'used_at': datetime.now().isoformat(),
            'draft_title': draft.get('title', 'Unknown')
        })
    else:
        # 字串陣列格式：加入檔名
        used_images.append(selected)

    with open(used_images_file, 'w') as f:
        json.dump(used_images, f, ensure_ascii=False, indent=2)

    print(f"📝 已記錄到已使用圖片清單")
    print(f"📊 剩餘可用圖片: {len(all_images) - len(used_images)} / {len(all_images)}")
else:
    print("❌ 沒有找到草稿檔案！")
    exit(1)
EOF

if [ $? -ne 0 ]; then
    echo "⚠️  圖片選擇失敗！" | tee -a "$LOG_FILE"
    exit 1
fi

echo "✅ 圖片選擇完成！" | tee -a "$LOG_FILE"

# 步驟 3：發佈到 WordPress（含精選圖片 + 分類 + 標籤）
echo -e "\n[步驟 3/3] 發佈到 WordPress..." | tee -a "$LOG_FILE"

# 找到最新草稿和封面圖片
LATEST_DRAFT=$(ls -t "$SCRIPT_DIR/../草稿/"*.md 2>/dev/null | head -1)
# 封面圖片：用步驟2選的圖片（從已使用圖片記錄取最新一筆）
FEATURED_IMG=$(python3 -c "
import json
with open('$SCRIPT_DIR/../已使用圖片.json') as f:
    data = json.load(f)
if isinstance(data, list) and data:
    print(data[-1].get('filename','') if isinstance(data[-1], dict) else data[-1])
elif isinstance(data, list):
    print('')
" 2>/dev/null)

# 從週主題規劃獲取今天的分類
TODAY_CATEGORY=$(python3 "$SCRIPT_DIR/week_planner.py" --today 2>/dev/null | grep "分類:" | cut -d':' -f2 | xargs)
[ -z "$TODAY_CATEGORY" ] && TODAY_CATEGORY="AI新知"

echo "📄 草稿: $LATEST_DRAFT" | tee -a "$LOG_FILE"
echo "🖼️  精選圖: $FEATURED_IMG" | tee -a "$LOG_FILE"
echo "📂 分類: $TODAY_CATEGORY" | tee -a "$LOG_FILE"

if [ -n "$LATEST_DRAFT" ]; then
    FEATURED_PATH="$SCRIPT_DIR/../圖片庫/$FEATURED_IMG"
    python3 "$SCRIPT_DIR/publish_article.py" "$LATEST_DRAFT" \
        --category "$TODAY_CATEGORY" \
        --featured "$FEATURED_PATH" \
        --status publish 2>&1 | tee -a "$LOG_FILE"
else
    echo "❌ 找不到草稿！" | tee -a "$LOG_FILE"
    exit 1
fi

if [ $? -ne 0 ]; then
    echo "❌ WordPress 發佈失敗！" | tee -a "$LOG_FILE"
    exit 1
fi

echo "✅ WordPress 發佈完成！" | tee -a "$LOG_FILE"

echo -e "\n==============================================" | tee -a "$LOG_FILE"
echo "✅ 所有步驟完成！" | tee -a "$LOG_FILE"
echo "時間：$(date)" | tee -a "$LOG_FILE"
echo "==============================================" | tee -a "$LOG_FILE"

exit 0
