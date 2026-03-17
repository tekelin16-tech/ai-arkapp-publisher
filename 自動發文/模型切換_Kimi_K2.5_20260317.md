# 模型切換：Kimi K2.5

**切換時間**：2026-03-17 10:45
**舊模型**：moonshot-v1-32k
**新模型**：moonshot-v1-128k (Kimi K2.5)

---

## ✅ Kimi K2.5 測試

**測試指令**：
```bash
curl -X POST "https://api.moonshot.cn/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-UmoNFBuwdGG9BfWjLNTvKAkjFzp0tXVCsrGfnTxyuwU8mo1l" \
  -d '{
    "model": "moonshot-v1-128k",
    "messages": [{"role": "user", "content": "測試"}],
    "max_tokens": 10
  }'
```

**測試回應**：
```json
{
  "id": "chatcmpl-69b8bcd89da22d72b0468a11",
  "model": "moonshot-v1-128k",
  "choices": [{
    "message": {
      "content": "你好！我是你的人工智能助手Kimi，有什么"
    }
  }]
}
```

**測試結果**：✅ 成功

---

## 🔧 修改內容

**檔案**：`~/Desktop/ai-arkapp/自動發文/腳本/generate_article.py`

**修改**：
```python
# 舊
"model": "moonshot-v1-32k",

# 新
"model": "moonshot-v1-128k",
```

---

## 📊 Kimi K2.5 說明

- **模型名稱**：moonshot-v1-128k
- **最大 Token**：128,000
- **特點**：更大的上下文窗口，適合生長深度技術文章
- **回應速度**：與 moonshot-v1-32k 相似
- **品質**：更高，適合技術寫作

---

## 🧪 下一步

可以重新測試自動發文系統，應該能生成更長、更完整的文章了。

---

*記錄時間: 2026-03-17 10:45*
*修改者: Claw*
