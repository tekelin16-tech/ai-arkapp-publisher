#!/usr/bin/env python3
"""
AI 學院自動發文系統 - 圖片生成模組
用途：使用 RunPod ComfyUI (FLUX.1-dev) 生成文章配圖
"""

import os
import json
import requests
import time
from datetime import datetime

# 配置
DRAFT_DIR = os.path.join(os.path.dirname(__file__), '..', '草稿')
RUNPOD_ENDPOINT = "dqr1qnc7csid2t"
RUNPOD_API_KEY = os.environ.get("RUNPOD_API_KEY", "your-api-key-here")
RUNPOD_API_URL = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT}/run"

def get_latest_draft():
    """獲取最新草稿"""
    drafts = []
    for filename in os.listdir(DRAFT_DIR):
        if filename.endswith('.md'):
            filepath = os.path.join(DRAFT_DIR, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                draft = json.load(f)
                drafts.append((filepath, draft))

    if not drafts:
        raise FileNotFoundError("沒有找到草稿檔案！請先執行 generate_article.py")

    # 按日期排序，返回最新的
    drafts.sort(key=lambda x: x[1]['date'], reverse=True)
    return drafts[0][0], drafts[0][1]

def generate_image_prompt(title, content):
    """根據文章內容生成圖片 prompt"""
    # 提取關鍵詞
    keywords = []
    for word in ["AI", "工具", "技術", "未來", "科技", "創新", "人工智能", "教學"]:
        if word in title:
            keywords.append(word)

    # 生成 prompt
    if keywords:
        prompt = f"Professional AI illustration featuring {', '.join(keywords)}. Modern, clean design, high quality, 4K, vibrant colors, futuristic style."
    else:
        prompt = "Professional AI illustration, modern technology concept, clean design, high quality, 4K, futuristic style."

    return prompt

def build_flux_workflow(prompt, width=768, height=768, steps=4, seed=0):
    """建立 FLUX.1-dev ComfyUI 工作流"""
    return {
        "1": {
            "inputs": {"text": prompt, "clip": ["30", 1]},
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "CLIP Text Encode (Positive Prompt)"}
        },
        "6": {
            "inputs": {"width": width, "height": height, "batch_size": 1},
            "class_type": "EmptySD3LatentImage",
            "_meta": {"title": "Empty SD3 Latent Image"}
        },
        "7": {
            "inputs": {"text": "", "clip": ["30", 1]},
            "class_type": "CLIPTextEncode",
            "_meta": {"title": "CLIP Text Encode (Negative Prompt)"}
        },
        "30": {
            "inputs": {"ckpt_name": "flux1-dev-fp8.safetensors"},
            "class_type": "CheckpointLoaderSimple",
            "_meta": {"title": "Load Checkpoint"}
        },
        "31": {
            "inputs": {
                "seed": seed, "steps": steps, "cfg": 1,
                "sampler_name": "euler", "scheduler": "simple",
                "denoise": 1, "model": ["30", 0],
                "positive": ["1", 0], "negative": ["7", 0],
                "latent_image": ["6", 0]
            },
            "class_type": "KSampler",
            "_meta": {"title": "KSampler"}
        },
        "8": {
            "inputs": {"samples": ["31", 0], "vae": ["30", 2]},
            "class_type": "VAEDecode",
            "_meta": {"title": "VAE Decode"}
        },
        "9": {
            "inputs": {"filename_prefix": "ComfyUI", "images": ["8", 0]},
            "class_type": "SaveImage",
            "_meta": {"title": "Save Image"}
        }
    }

def runpod_generate_image(prompt):
    """使用 RunPod ComfyUI 生成圖片"""
    print(f"📝 Prompt: {prompt}")

    workflow = build_flux_workflow(prompt, width=768, height=768, steps=4, seed=42)

    payload = {
        "input": {
            "workflow": workflow,
            "images": []
        }
    }

    headers = {
        "Authorization": f"Bearer {RUNPOD_API_KEY}",
        "Content-Type": "application/json"
    }

    print("⏳ 正在發送請求到 RunPod...")
    response = requests.post(RUNPOD_API_URL, json=payload, headers=headers)

    if response.status_code != 200:
        raise Exception(f"RunPod API 錯誤：{response.status_code} - {response.text}")

    job_id = response.json().get('id')
    print(f"✅ 任務已提交：{job_id}")

    # 輪詢任務狀態
    # ComfyUI serverless worker 冷啟動可能需要 60-120 秒，加上生成時間
    status_url = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT}/status/{job_id}"
    max_wait_seconds = 300  # 最多等待 5 分鐘
    poll_interval = 5  # 每 5 秒輪詢一次
    elapsed = 0

    while elapsed < max_wait_seconds:
        status_response = requests.get(status_url, headers=headers)
        status_data = status_response.json()

        status = status_data.get('status')
        print(f"⏳ 任務狀態：{status}（已等待 {elapsed}s / {max_wait_seconds}s）")

        if status == 'COMPLETED':
            output = status_data.get('output')
            if output is None:
                raise Exception("RunPod 任務完成但沒有 output")

            # ComfyUI 回傳格式：{"message": "...", "images": [{"image": "base64...", "filename": "...", "type": "base64"}]}
            image_data = None

            if isinstance(output, dict):
                images = output.get('images', [])
                if images and isinstance(images[0], dict):
                    # base64 格式
                    if images[0].get('type') == 'base64' or 'image' in images[0] or 'data' in images[0]:
                        b64_data = images[0].get('data') or images[0].get('image', '')
                        filename = images[0].get('filename', 'output.png')
                        # 保存 base64 圖片到本地
                        import base64
                        save_dir = os.path.join(os.path.dirname(__file__), '..', '圖片')
                        os.makedirs(save_dir, exist_ok=True)
                        save_path = os.path.join(save_dir, filename)
                        with open(save_path, 'wb') as f:
                            f.write(base64.b64decode(b64_data))
                        print(f"✅ 圖片已保存到：{save_path}")
                        image_data = save_path
                    # URL 格式
                    elif 'url' in images[0]:
                        image_data = images[0]['url']
                elif images and isinstance(images[0], str):
                    image_data = images[0]
                else:
                    image_data = output.get('image') or output.get('image_url') or output.get('result')
            elif isinstance(output, str):
                image_data = output

            if image_data:
                print(f"✅ 圖片生成完成：{image_data}")
                return image_data
            else:
                print(f"⚠️  output 格式未知：{str(output)[:200]}")
                raise Exception(f"無法從 output 提取圖片")

        elif status == 'FAILED':
            error = status_data.get('error', '未知錯誤')
            raise Exception(f"RunPod 任務失敗：{error}")

        time.sleep(poll_interval)
        elapsed += poll_interval

    raise Exception(f"RunPod 任務超時（等待超過 {max_wait_seconds} 秒）")

def save_image_url(filepath, image_url):
    """將圖片 URL 保存到草稿檔案"""
    with open(filepath, 'r', encoding='utf-8') as f:
        draft = json.load(f)

    draft['image_url'] = image_url
    draft['image_generated'] = True
    draft['image_generated_at'] = datetime.now().isoformat()

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(draft, f, ensure_ascii=False, indent=2)

def main():
    print("=" * 60)
    print("AI 學院 - 圖片生成")
    print("=" * 60)

    try:
        # 獲取最新草稿
        print("\n⏳ 正在獲取最新草稿...")
        filepath, draft = get_latest_draft()
        title = draft['title']
        content = draft['content']

        print(f"📝 文章標題：{title}")

        # 檢查是否已經生成圖片
        if draft.get('image_generated'):
            print(f"⚠️  圖片已生成：{draft['image_url']}")
            print("跳過圖片生成。")
            return

        # 生成 prompt
        print("\n⏳ 正在生成 prompt...")
        prompt = generate_image_prompt(title, content)
        print(f"✅ Prompt 已生成")

        # 使用 RunPod 生成圖片
        print("\n⏳ 正在生成圖片（RunPod ComfyUI）...")
        image_url = runpod_generate_image(prompt)

        # 保存圖片 URL
        print("\n⏳ 正在保存圖片 URL...")
        save_image_url(filepath, image_url)
        print(f"✅ 圖片 URL 已保存")

        print("\n" + "=" * 60)
        print("✅ 圖片生成完成！")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ 錯誤：{e}")
        raise

if __name__ == "__main__":
    main()
