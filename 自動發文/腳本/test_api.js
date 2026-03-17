const api_url = "https://api.moonshot.cn/v1/chat/completions";
const headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer sk-UmoNFBuwdGG9BfWjLNTvKAkjFzp0tXVCsrGfnTxyuwU8mo1l"
};

const payload = {
    model: "moonshot-v1-128k",
    messages: [
        { role: "system", content: "你是一位資深的 AI 基礎設施技術專家，擅長深度技術寫作。" },
        { role: "user", content: "測試在腳本目錄下執行" }
    ],
    temperature: 0.6,
    max_tokens: 100
};

fetch(api_url, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(payload)
})
.then(response => response.json())
.then(data => {
    const content = data.choices[0].message.content;
    console.log(`✅ 成功: ${content.length} 字`);
    console.log(content);
})
.catch(error => console.log(`❌ 失敗: ${error.message}`));
