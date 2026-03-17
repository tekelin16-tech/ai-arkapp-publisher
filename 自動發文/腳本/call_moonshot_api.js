#!/usr/bin/env node
/**
 * Moonshot API 呼叫腳本
 * 用途：繞過 Python requests 的環境問題
 */

const api_url = "https://api.moonshot.cn/v1/chat/completions";
const headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer sk-UmoNFBuwdGG9BfWjLNTvKAkjFzp0tXVCsrGfnTxyuwU8mo1l"
};

// 從命令列參數讀取 prompt
const args = process.argv.slice(2);
if (args.length === 0) {
    console.error("用法: node call_moonshot_api.js <prompt>");
    process.exit(1);
}

const prompt = args.join(' ');

const payload = {
    model: "moonshot-v1-128k",
    messages: [
        { role: "system", content: "你是一位資深的 AI 基礎設施技術專家，擅長深度技術寫作。" },
        { role: "user", content: prompt }
    ],
    temperature: 0.6,
    max_tokens: 5000
};

fetch(api_url, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(payload)
})
.then(response => {
    if (response.status === 401) {
        console.error("ERROR: 401 Unauthorized");
        process.exit(1);
    }
    if (!response.ok) {
        return response.text().then(text => {
            console.error(`ERROR: ${response.status} ${text}`);
            process.exit(1);
        });
    }
    return response.json();
})
.then(data => {
    if (data) {
        const content = data.choices[0].message.content;
        console.log(content);
    }
})
.catch(error => {
    console.error(`ERROR: ${error.message}`);
    process.exit(1);
});
