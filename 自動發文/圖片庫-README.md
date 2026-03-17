# 批次圖片生成系統

一次性生成 100 張多樣化 AI 主題圖片，記錄檔名供日後使用。

## 📋 功能特點

- **100 個多樣化主題**：AI 工具、科技趨勢、未來生活、教育學習、創意設計
- **批次並發處理**：預設同時 3 個任務，可調整
- **自動紀錄**：生成後自動記錄檔名、主題、seed 到 JSON
- **成本優化**：768×768、4 steps，單張約 $0.008

## 🚀 使用方式

### 生成全部 100 張
```bash
cd ~/Desktop/ai-arkapp/自動發文/腳本
python3 batch_generate_images.py
```

### 生成部分（例如從第 20 張開始，生成 10 張）
```bash
python3 batch_generate_images.py --start 20 --count 10
```

### 調整並發數量（例如同時 5 個任務）
```bash
python3 batch_generate_images.py --concurrent 5
```

## 📁 輸出結構

```
~/Desktop/ai-arkapp/自動發文/
├── 圖片庫/
│   ├── batch_000_1000.png
│   ├── batch_001_1001.png
│   ├── batch_002_1002.png
│   └── ... (共 100 張)
└── 圖片紀錄.json
```

## 📊 圖片紀錄格式

```json
{
  "images": [
    {
      "index": 0,
      "topic": "AI chatbot assistant with friendly interface",
      "filename": "batch_000_1000.png",
      "filepath": ".../圖片庫/batch_000_1000.png",
      "seed": 1000,
      "generated_at": "2026-03-15T19:30:00"
    }
  ],
  "total_generated": 100,
  "created_at": "2026-03-15T19:00:00"
}
```

## 💰 成本預估

| 項目 | 數值 |
|------|------|
| 單張成本 | ~$0.008 USD |
| 100 張總成本 | ~$0.80 USD (約 25 台幣) |
| 預估時間 | 15-20 分鐘 (並發 3 個) |

## 📝 主題分類

| 類別 | 數量 | 說明 |
|------|------|------|
| AI 工具 | 20 張 | Chatbot、圖片生成、語音辨識等 |
| 科技趨勢 | 20 張 | 量子計算、VR/AR、區塊鏈等 |
| 未來生活 | 20 張 | 智慧家居、穿戴裝置等 |
| 教育學習 | 20 張 | 線上學習、AI 家教等 |
| 創意設計 | 20 張 | UI/UX、3D 渲染、動畫等 |

## ⚠️ 注意事項

1. **RunPod 餘額**：確保帳戶有足夠餘額（建議至少 $1）
2. **生成時間**：100 張約需 15-20 分鐘
3. **網路穩定**：過程中保持網路連線
4. **儲存空間**：100 張約需 70-80 MB

## 🔧 進階用法

### 查看生成進度
```bash
tail -f ~/Desktop/ai-arkapp/自動發文/圖片紀錄.json
```

### 檢查已生成數量
```bash
ls ~/Desktop/ai-arkapp/自動發文/圖片庫/ | wc -l
```

### 繼續未完成批次
如果中斷，可以從最後的索引繼續：
```bash
# 查看最後生成的索引
python3 -c "import json; d=json.load(open('../圖片紀錄.json')); print(len(d['images']))"

# 從該索引繼續
python3 batch_generate_images.py --start 50 --count 50
```
