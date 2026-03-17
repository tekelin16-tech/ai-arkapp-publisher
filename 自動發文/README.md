# AI 學院自動發文系統

**建立日期：** 2026-03-15
**專案：** ai.arkapp.pw（Mate Pro AI - AI 學院）
**伺服器：** arkcasa@ai.arkapp.pw

---

## 📋 系統說明

自動化 AI 學院新文章發佈流程，包含：
1. ✅ AI 生成文章內容
2. ✅ RunPod ComfyUI 生成配圖
3. ✅ 上傳到 WordPress
4. ✅ 排程定期發佈

---

## 🛠️ 技術棧

### 文章生成
- **模型：** GLM-4.7（透過 OpenClaw API）
- **功能：** 生成 SEO 優化文章
- **主題：** AI 工具、趨勢、教學

### 圖片生成
- **RunPod Worker：** ComfyUI (FLUX.1-dev)
- **Endpoint ID：** `dqr1qnc7csid2t`
- **功能：** 生成文章封面圖、插圖

### WordPress 發佈
- **方法：** wp-cli（WordPress 命令列工具）
- **伺服器：** arkcasa@ai.arkapp.pw
- **路徑：** `/var/www/ai.arkapp.pw/`

---

## 📁 專案結構

```
~/Desktop/ai-arkapp/自動發文/
├── README.md              （本檔案）
├── 腳本/
│   ├── generate_article.py     # 生成文章內容
│   ├── generate_images.py      # 生成配圖
│   ├── publish_article.py      # 發佈到 WordPress
│   └── run_auto_publisher.sh  # 主執行腳本
├── 草稿/                  # 存放生成的草稿
└── 日誌/                  # 執行日誌
```

---

## 🚀 使用方式

### 手動發文

```bash
cd ~/Desktop/ai-arkapp/自動發文/腳本
./run_auto_publisher.sh
```

### 自動排程

```bash
# 添加 cron job（每天晚上 9 點）
0 21 * * * /home/claw/Desktop/ai-arkapp/自動發文/腳本/run_auto_publisher.sh >> ~/Desktop/ai-arkapp/自動發文/日誌/schedule.log 2>&1
```

### 週主題規劃機制

- **一次規劃一週**（7天）的文章主題
- 四大分類輪換：AI工具 → AI趨勢 → AI教學 → AI應用
- 主題不重複（60個主題庫）
- 規劃檔案：`週主題規劃.json`

### 圖片選擇機制

- 從 `圖片庫/` (100 張) 中**隨機選擇**
- **用過的圖片不再使用**（記錄在 `已使用圖片.json`）
- 100 張約可使用 3 個多月
- 用完後可重新執行 `batch_generate_images.py` 補充

---

## 📝 工作流程

```
1. generate_article.py
   ↓
   使用 GLM-4.7 生成文章
   - 自動選擇主題
   - SEO 優化標題
   - 生成完整內容
   ↓
2. generate_images.py
   ↓
   使用 RunPod ComfyUI 生成圖片
   - 根據文章內容生成 prompt
   - 生成封面圖（16:9）
   - 生成內文插圖（4:3）
   ↓
3. publish_article.py
   ↓
   上傳到 WordPress
   - SSH 登入 arkcasa@ai.arkapp.pw
   - 使用 wp-cli 建立文章
   - 上傳圖片並插入
   - 設定分類和標籤
   ↓
   ✅ 文章發佈完成！
```

---

## 🔧 配置

### WordPress 配置

```python
# publish_article.py
WP_HOST = "ai.arkapp.pw"
WP_USER = "arkcasa"
WP_PATH = "/var/www/ai.arkapp.pw/"
```

### RunPod 配置

```python
# generate_images.py
RUNPOD_ENDPOINT = "dqr1qnc7csid2t"
RUNPOD_API_KEY = "YOUR_RUNPOD_API_KEY"
```

### 文章主題配置

```python
# generate_article.py
TOPICS = [
    "AI 工具介紹",
    "AI 趨勢分析",
    "AI 實用技巧",
    "AI 教學",
]
```

---

## 📊 排程計畫

| 頻率 | 時間 | 內容 |
|------|------|------|
| **每天** | **晚上 9 點** | **AI 工具/趨勢/教學** |

---

## 💾 備註

- 伺服器 SSH：`ssh -i ~/Desktop/key/id_ed25519 arkcasa@ai.arkapp.pw`
- RunPod Skill：`/home/claw/.openclaw/workspace/skills/runpod-skill/`
- WordPress 路徑：`/var/www/ai.arkapp.pw/`
- 日誌檔案：`~/Desktop/ai-arkapp/自動發文/日誌/`
