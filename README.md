# ai.arkapp.pw 專案工作檔

**建立日期：** 2026-03-15
**負責人：** Ocean
**助理：** Claw 🐾

---

## 📋 伺服器資訊

**SSH 登入：**
```bash
ssh -i /home/claw/Desktop/key/id_ed25519 arkcasa@ai.arkapp.pw
```

- 主機名：`server1.ark.casa`
- 使用者：`arkcasa`
- OS：Linux Debian 6.1.162-1 (x86_64)

---

## 🌐 網站資訊

**網站：** https://ai.arkapp.pw/
**名稱：** Mate Pro AI（AI 學院）
**性質：** AI 工具介紹、教學網站
**用戶確認：** ✅ 這是 AI 學院（arkcasa）

### 分類
- 新聞（AI News）
- 每日AI
- 工具收錄
- 線上課程

---

## ✅ 文章檢查結果

**檢查日期：** 2026-03-15
**狀態：** 所有文章都有圖片（無需生成）
**用戶確認：** ✅ 這是 AI 學院（arkcasa）

### 📊 統計結果

- 有效文章：19 篇（每日AI 16 篇 + 新聞 3 篇）
- 有圖片：19 篇（100%）
- 無圖片：0 篇

### 📝 文章清單

#### 每日AI（16 篇）

| # | 文章標題 | 圖片數量 | 狀態 |
|---|---------|---------|------|
| 1 | 最強代碼審查工具：CodeRabbit AI 軟體開發團隊必備 | 30 張 | ✅ |
| 2 | FRVR AI來了，人人皆可遊戲創作的未來 | 27 張 | ✅ |
| 3 | Copilot Pro還是ChatGPT Plus，選擇更適合你的AI工具 | 30 張 | ✅ |
| 4 | Character AI機器人：從歷史名人到虛構角色的對話 | 31 張 | ✅ |
| 5 | 5個超實用日常AI工具，讓工作事半功倍 | 34 張 | ✅ |
| 6 | 2024年5個實用AI藝術生成工具 | 34 張 | ✅ |
| 7 | 提升開發效率：6款Coding AI工具精選介紹！ | 36 張 | ✅ |
| 8 | 免費AI繪圖工具Craiyon簡單教學 | 36 張 | ✅ |
| 9 | AI影片工具Genmo簡化創作：3步驟輕鬆上手指南 | 46 張 | ✅ |
| 10 | 5個AI工具介紹-寫作和內容創作 | 38 張 | ✅ |
| 11 | Nvidia CEO黃仁勳也愛用！結合AI的搜尋引擎Perplexity是什麼？ | 46 張 | ✅ |
| 12 | 告別剪接疲勞：Pictory為你節省時間與心力 | 38 張 | ✅ |
| 13 | 7個AI工具幫助老師提升教學效率和質量 | 27 張 | ✅ |
| 14 | 解鎖音樂創作的無限可能：Suno 音樂生成器 | 29 張 | ✅ |
| 15 | Gamma AI 如何讓你的簡報脫穎而出：打造引人入勝的簡報 | 40 張 | ✅ |
| 16 | 怎樣通過Gemini找到靈感和創意點子？ | 34 張 | ✅ |

#### 新聞（3 篇）

| # | 文章標題 | 圖片數量 | 狀態 |
|---|---------|---------|------|
| 1 | Claude Sonnet 2025：Anthropic最新AI助手的強大功能 | 9 張 | ✅ |
| 2 | 2025年AI工具趨勢預測：ChatGPT-5、多模態AI與個人化助手的興起 | 9 張 | ✅ |
| 3 | ChatGPT-5正式發布：功能全解析與使用指南 | 9 張 | ✅ |

---

## 🤖 自動發文系統

**建立日期：** 2026-03-15
**狀態：** ✅ 基礎功能已完成，⏳ 待測試圖片生成和 WordPress 發佈

### 系統功能

1. **AI 文章生成** - 使用 GLM-4.7 生成 SEO 優化文章
2. **RunPod 圖片生成** - 使用 ComfyUI (FLUX.1-dev) 生成配圖
3. **WordPress 自動發佈** - SSH 登入 + wp-cli 發佈文章
4. **排程定期發文** - 設定 cron job 自動執行

### 使用方式

**手動發文：**
```bash
cd ~/Desktop/ai-arkapp/自動發文/腳本
./run_auto_publisher.sh
```

**分步執行：**
```bash
# 1. 生成文章
python3 generate_article.py

# 2. 生成圖片
python3 generate_images.py

# 3. 發佈到 WordPress
python3 publish_article.py
```

### 發文計畫

| 日期 | 時間 | 主題類別 |
|------|------|---------|
| **每天** | **下午 3 點** | **AI 工具/趨勢/教學** |

**詳細說明：** 見 `自動發文/README.md`

---

## 🛠️ 檢查腳本

**腳本位置：** `~/Desktop/ai-arkapp/腳本/`

### check_ai_arkapp_articles.py
檢查 ai.arkapp.pw 文章圖片（第1 頁）

### check_all_ai_arkapp.py
檢查 ai.arkapp.pw 文章圖片（第1-2 頁）

### check_ai_arkapp_page3.py
檢查 ai.arkapp.pw 文章圖片（第 3 頁）

### check_ai_news_articles.py
檢查新聞分類文章圖片

**使用方式：**
```bash
cd ~/Desktop/ai-arkapp/腳本
python3 check_ai_arkapp_articles.py    # 第 1 頁
python3 check_all_ai_arkapp.py        # 第 1-2 頁
python3 check_ai_arkapp_page3.py      # 第 3 頁
python3 check_ai_news_articles.py     # 新聞分類
```

---

## 🛠️ 可用工具

### RunPod Serverless Workers

1. **Face Swap** (Endpoint: `kwip2f5mdygxlj`)
   - GPU: 24 GB
   - 功能：換臉

2. **Wan2.2 with LoRA** (Endpoint: `9ymho3tf7a8glq`)
   - GPU: 32 GB
   - 功能：文字/圖生成影片

3. **ComfyUI** (Endpoint: `dqr1qnc7csid2t`)
   - GPU: 24 GB
   - 功能：FLUX.1-dev 圖片生成
   - 用途：生成文章封面、插圖

**使用方式：**
```bash
cd /home/claw/.openclaw/workspace/skills/runpod-skill/scripts
python3 runpod.py comfyui "prompt"
```

---

## 📂 檔案結構

```
~/Desktop/ai-arkapp/
├── README.md                      （本檔案）
├── 檢查結果/
│   └── 報告.md                  # 19 篇文章，全部有圖片
├── 腳本/
│   ├── check_ai_arkapp_articles.py
│   ├── check_all_ai_arkapp.py
│   ├── check_ai_arkapp_page3.py
│   └── check_ai_news_articles.py
└── 自動發文/
    ├── README.md                 # 系統說明
    ├── 總覽.md                  # 系統狀態
    ├── 腳本/
    │   ├── generate_article.py   # 文章生成
    │   ├── generate_images.py    # 圖片生成
    │   ├── publish_article.py    # WordPress 發佈
    │   └── run_auto_publisher.sh # 主執行腳本
    ├── 草稿/                     # 生成的文章草稿
    └── 日誌/                     # 執行日誌
```

---

## 📝 待辦事項

- [ ] 測試自動發文系統（圖片生成 + WordPress 發佈）
- [ ] 加入 cron 排程
- [ ] 優化文章生成內容（加入更多主題和變化）
- [ ] 檢查更多文章（第 4 頁之後）

---

## 💾 備註

- SSH 金鑰：`/home/claw/Desktop/key/id_ed25519`
- 記憶檔案：`/home/claw/.openclaw/workspace/memory/2026-03-15.md`
- RunPod Skill：`/home/claw/.openclaw/workspace/skills/runpod-skill/`
- 檢查日期：2026-03-15
- 結論：所有已檢查文章都有圖片，無需生成新圖片
- 用戶確認：這是 AI 學院（arkcasa）
- 自動發文系統已建立：`~/Desktop/ai-arkapp/自動發文/`
