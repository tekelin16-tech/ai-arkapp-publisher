#!/usr/bin/env python3
"""
AI 學院 - 批次圖片生成系統
用途：一次性生成 100 張多樣化主題的圖片，記錄檔名供日後使用
"""

import os
import json
import requests
import time
import base64
from datetime import datetime
from pathlib import Path

# 配置
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', '圖片庫')
RECORD_FILE = os.path.join(os.path.dirname(__file__), '..', '圖片紀錄.json')
RUNPOD_ENDPOINT = "dqr1qnc7csid2t"
RUNPOD_API_KEY = os.environ.get("RUNPOD_API_KEY", "your-api-key-here")
RUNPOD_API_URL = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT}/run"

# 多樣化主題清單
TOPICS = [
    # AI 工具類 (20張)
    "AI chatbot assistant with friendly interface",
    "Machine learning neural network visualization",
    "AI image generation interface",
    "Natural language processing concept",
    "AI code assistant for developers",
    "Voice recognition AI technology",
    "AI video editing software interface",
    "Smart home AI automation system",
    "AI music composition software",
    "AI data analytics dashboard",
    "AI translation technology concept",
    "AI-powered search engine",
    "AI content writing assistant",
    "AI customer service chatbot",
    "AI recommendation system",
    "AI facial recognition technology",
    "AI autonomous driving system",
    "AI medical diagnosis assistant",
    "AI financial trading algorithm",
    "AI cybersecurity protection system",
    
    # 科技趨勢類 (20張)
    "Futuristic city with flying cars",
    "Quantum computer processor",
    "Blockchain technology network",
    "Virtual reality headset experience",
    "Augmented reality glasses interface",
    "5G network tower infrastructure",
    "Internet of Things smart devices",
    "Cloud computing data center",
    "Edge computing architecture",
    "Digital twin technology concept",
    "Metaverse virtual world",
    "Web3 decentralized internet",
    "NFT digital art marketplace",
    "Cryptocurrency mining farm",
    "Smart contract blockchain",
    "Decentralized finance DeFi",
    "Green technology renewable energy",
    "Electric vehicle charging station",
    "Space exploration rocket launch",
    "Satellite communication network",
    
    # 未來生活類 (20張)
    "Smart home living room automation",
    "Robot vacuum cleaner working",
    "Smart kitchen with AI cooking",
    "Wearable fitness tracker device",
    "Smartwatch with health monitoring",
    "Wireless earbuds with AI assistant",
    "Smart mirror with display",
    "Digital art frame on wall",
    "Smart doorbell with camera",
    "Robot lawn mower working",
    "Smart thermostat control",
    "Intelligent lighting system",
    "Smart refrigerator with screen",
    "Robot pet companion",
    "Smart bed with sleep tracking",
    "Digital assistant speaker",
    "Smart security camera system",
    "Automated window blinds",
    "Smart sprinkler system",
    "Wireless charging station",
    
    # 教育學習類 (20張)
    "Online learning platform interface",
    "Virtual classroom with students",
    "AI tutor helping student",
    "Interactive whiteboard technology",
    "Digital textbook on tablet",
    "Language learning app interface",
    "Coding education for kids",
    "STEM robotics kit",
    "Virtual science laboratory",
    "3D modeling education software",
    "Gamified learning platform",
    "Personalized learning dashboard",
    "Remote education technology",
    "Digital library with e-books",
    "AI essay grading system",
    "Smart study planner app",
    "Virtual reality field trip",
    "Collaborative online workspace",
    "Digital note-taking application",
    "Educational video platform",
    
    # 創意設計類 (20張)
    "Graphic design software interface",
    "3D rendering of modern architecture",
    "UI UX design wireframe",
    "Logo design creation process",
    "Typography and font design",
    "Color palette selection tool",
    "Photo editing software workspace",
    "Video production timeline",
    "Animation keyframe editing",
    "Motion graphics design",
    "Brand identity design concept",
    "Packaging design mockup",
    "Website design template",
    "Mobile app interface design",
    "Icon design set collection",
    "Infographic data visualization",
    "Social media post template",
    "Presentation slide design",
    "Business card design layout",
    "Poster design with typography"
]

def build_flux_workflow(prompt, width=1024, height=1024, steps=10, seed=0):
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

def submit_job(prompt, seed):
    """提交圖片生成任務"""
    workflow = build_flux_workflow(prompt, width=768, height=768, steps=4, seed=seed)
    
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
    
    response = requests.post(RUNPOD_API_URL, json=payload, headers=headers)
    
    if response.status_code != 200:
        raise Exception(f"API 錯誤：{response.status_code} - {response.text}")
    
    return response.json().get('id')

def check_job_status(job_id):
    """檢查任務狀態"""
    status_url = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT}/status/{job_id}"
    headers = {"Authorization": f"Bearer {RUNPOD_API_KEY}"}
    
    response = requests.get(status_url, headers=headers)
    return response.json()

def save_image_from_base64(b64_data, filename):
    """保存 base64 圖片"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, 'wb') as f:
        f.write(base64.b64decode(b64_data))
    
    return filepath

def load_record():
    """載入圖片紀錄"""
    if os.path.exists(RECORD_FILE):
        with open(RECORD_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"images": [], "total_generated": 0, "created_at": datetime.now().isoformat()}

def save_record(record):
    """保存圖片紀錄"""
    with open(RECORD_FILE, 'w', encoding='utf-8') as f:
        json.dump(record, f, ensure_ascii=False, indent=2)

def generate_batch(start_index=0, count=100, max_concurrent=3):
    """
    批次生成圖片
    
    Args:
        start_index: 從第幾個主題開始
        count: 要生成多少張
        max_concurrent: 同時進行的最大任務數
    """
    print("=" * 70)
    print("AI 學院 - 批次圖片生成系統")
    print("=" * 70)
    print(f"\n📊 生成計畫：")
    print(f"   - 起始索引：{start_index}")
    print(f"   - 生成數量：{count}")
    print(f"   - 並發數量：{max_concurrent}")
    print(f"   - 輸出目錄：{OUTPUT_DIR}")
    print(f"   - 紀錄檔案：{RECORD_FILE}")
    
    # 載入紀錄
    record = load_record()
    
    # 準備任務
    jobs = []
    for i in range(start_index, min(start_index + count, len(TOPICS))):
        topic = TOPICS[i]
        seed = i + 1000  # 使用不同 seed 確保多樣性
        jobs.append({
            "index": i,
            "topic": topic,
            "seed": seed,
            "job_id": None,
            "status": "pending",
            "filename": None,
            "filepath": None
        })
    
    print(f"\n📝 主題清單（前 5 個）：")
    for job in jobs[:5]:
        print(f"   {job['index']+1}. {job['topic']}")
    if len(jobs) > 5:
        print(f"   ... 還有 {len(jobs)-5} 個主題")
    
    # 提交任務（批次）
    print(f"\n🚀 開始提交任務...")
    active_jobs = []
    completed = 0
    failed = 0
    
    for job in jobs:
        try:
            job_id = submit_job(job['topic'], job['seed'])
            job['job_id'] = job_id
            job['status'] = 'submitted'
            active_jobs.append(job)
            print(f"   ✅ 已提交 [{job['index']+1}/{len(jobs)}]: {job['topic'][:40]}...")
            
            # 控制並發數量
            while len(active_jobs) >= max_concurrent:
                time.sleep(2)
                # 檢查並移除已完成的任務
                for aj in active_jobs[:]:
                    status_data = check_job_status(aj['job_id'])
                    status = status_data.get('status')
                    
                    if status == 'COMPLETED':
                        output = status_data.get('output', {})
                        images = output.get('images', [])
                        
                        if images and isinstance(images[0], dict):
                            b64_data = images[0].get('data') or images[0].get('image', '')
                            filename = f"batch_{aj['index']:03d}_{aj['seed']}.png"
                            filepath = save_image_from_base64(b64_data, filename)
                            
                            aj['status'] = 'completed'
                            aj['filename'] = filename
                            aj['filepath'] = filepath
                            
                            # 加入紀錄
                            record['images'].append({
                                "index": aj['index'],
                                "topic": aj['topic'],
                                "filename": filename,
                                "filepath": filepath,
                                "seed": aj['seed'],
                                "generated_at": datetime.now().isoformat()
                            })
                            record['total_generated'] = len(record['images'])
                            save_record(record)
                            
                            completed += 1
                            print(f"   🎉 完成 [{completed}/{len(jobs)}]: {filename}")
                        
                        active_jobs.remove(aj)
                        
                    elif status == 'FAILED':
                        aj['status'] = 'failed'
                        aj['error'] = status_data.get('error', 'Unknown error')
                        failed += 1
                        print(f"   ❌ 失敗 [{failed}]: {aj['topic'][:40]}... - {aj['error']}")
                        active_jobs.remove(aj)
                
        except Exception as e:
            print(f"   ❌ 提交失敗 [{job['index']+1}]: {e}")
            job['status'] = 'error'
            job['error'] = str(e)
            failed += 1
    
    # 等待剩餘任務完成
    print(f"\n⏳ 等待剩餘 {len(active_jobs)} 個任務完成...")
    while active_jobs:
        time.sleep(5)
        for aj in active_jobs[:]:
            try:
                status_data = check_job_status(aj['job_id'])
                status = status_data.get('status')
                
                if status == 'COMPLETED':
                    output = status_data.get('output', {})
                    images = output.get('images', [])
                    
                    if images and isinstance(images[0], dict):
                        b64_data = images[0].get('data') or images[0].get('image', '')
                        filename = f"batch_{aj['index']:03d}_{aj['seed']}.png"
                        filepath = save_image_from_base64(b64_data, filename)
                        
                        aj['status'] = 'completed'
                        aj['filename'] = filename
                        aj['filepath'] = filepath
                        
                        record['images'].append({
                            "index": aj['index'],
                            "topic": aj['topic'],
                            "filename": filename,
                            "filepath": filepath,
                            "seed": aj['seed'],
                            "generated_at": datetime.now().isoformat()
                        })
                        record['total_generated'] = len(record['images'])
                        save_record(record)
                        
                        completed += 1
                        print(f"   🎉 完成 [{completed}/{len(jobs)}]: {filename}")
                    
                    active_jobs.remove(aj)
                    
                elif status == 'FAILED':
                    aj['status'] = 'failed'
                    aj['error'] = status_data.get('error', 'Unknown error')
                    failed += 1
                    print(f"   ❌ 失敗 [{failed}]: {aj['topic'][:40]}...")
                    active_jobs.remove(aj)
                    
            except Exception as e:
                print(f"   ⚠️ 檢查狀態失敗: {e}")
    
    # 最終報告
    print("\n" + "=" * 70)
    print("📊 批次生成完成報告")
    print("=" * 70)
    print(f"✅ 成功：{completed}")
    print(f"❌ 失敗：{failed}")
    print(f"📁 輸出目錄：{OUTPUT_DIR}")
    print(f"📋 紀錄檔案：{RECORD_FILE}")
    print(f"💰 預估成本：${completed * 0.008:.2f} USD")
    print("=" * 70)
    
    return completed, failed

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='批次生成 AI 圖片')
    parser.add_argument('--start', type=int, default=0, help='起始索引 (0-99)')
    parser.add_argument('--count', type=int, default=100, help='生成數量')
    parser.add_argument('--concurrent', type=int, default=3, help='並發數量')
    
    args = parser.parse_args()
    
    generate_batch(args.start, args.count, args.concurrent)

if __name__ == "__main__":
    main()
