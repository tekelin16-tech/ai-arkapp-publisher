#!/usr/bin/env python3
"""
AI 學院 - 對立評價文章優化系統
用途：文章生成後經過多輪對立評價，迭代優化3-5次
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

DRAFT_DIR = os.path.join(os.path.dirname(__file__), '..', '草稿')
REVIEW_DIR = os.path.join(os.path.dirname(__file__), '..', '評價記錄')

def ensure_dirs():
    """確保目錄存在"""
    os.makedirs(DRAFT_DIR, exist_ok=True)
    os.makedirs(REVIEW_DIR, exist_ok=True)

class ArticleReviewer:
    """文章評價者（對立角色）"""
    
    def __init__(self, role_name, focus_areas):
        self.role_name = role_name
        self.focus_areas = focus_areas
    
    def review(self, title, content, iteration):
        """執行評價"""
        print(f"\n{'='*60}")
        print(f"🔍 {self.role_name} - 第 {iteration} 輪評價")
        print(f"{'='*60}")
        
        issues = []
        suggestions = []
        
        # 依評價焦點檢查
        for area in self.focus_areas:
            area_issues, area_suggestions = self._check_area(area, title, content)
            issues.extend(area_issues)
            suggestions.extend(area_suggestions)
        
        # 計算分數
        score = max(0, 100 - len(issues) * 5)
        
        review_result = {
            "reviewer": self.role_name,
            "iteration": iteration,
            "timestamp": datetime.now().isoformat(),
            "score": score,
            "issues": issues,
            "suggestions": suggestions,
            "overall_comment": self._generate_comment(score, issues)
        }
        
        # 顯示評價結果
        print(f"📊 評分: {score}/100")
        print(f"\n❌ 發現問題 ({len(issues)} 個):")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")
        
        print(f"\n💡 改進建議 ({len(suggestions)} 個):")
        for i, suggestion in enumerate(suggestions, 1):
            print(f"   {i}. {suggestion}")
        
        print(f"\n📝 總評: {review_result['overall_comment']}")
        
        return review_result
    
    def _check_area(self, area, title, content):
        """檢查特定領域"""
        issues = []
        suggestions = []
        
        if area == "技術深度":
            if len(content) < 2000:
                issues.append("內容過短，技術深度可能不足")
                suggestions.append("增加更多技術細節和實作步驟")
            if "範例" not in content and "example" not in content.lower():
                issues.append("缺乏程式碼或實作範例")
                suggestions.append("加入可執行的程式碼範例")
            if "原理" not in content and "機制" not in content:
                issues.append("缺少原理解析")
                suggestions.append("補充技術原理說明")
        
        elif area == "結構邏輯":
            headers = re.findall(r'^##+\s+.+$', content, re.MULTILINE)
            if len(headers) < 3:
                issues.append("文章結構層次不夠")
                suggestions.append("增加更多小標題，提升可讀性")
            if content.count('\n\n') < 10:
                issues.append("段落過長")
                suggestions.append("適當分段，每段控制在3-5行")
        
        elif area == "實用價值":
            if "步驟" not in content and "流程" not in content:
                issues.append("缺少實作流程")
                suggestions.append("加入具體的操作步驟")
            actionable = ["可以", "建議", "做法", "方法", "技巧"]
            if not any(word in content for word in actionable):
                issues.append("缺乏可執行的建議")
                suggestions.append("增加更多實用的技巧和方法")
        
        elif area == "SEO優化":
            if len(title) < 10 or len(title) > 60:
                issues.append(f"標題長度不當 ({len(title)} 字)")
                suggestions.append("標題控制在 10-60 字之間")
            keywords = ["AI", "教學", "指南", "實戰", "技巧"]
            matched = [k for k in keywords if k in title or k in content[:500]]
            if len(matched) < 2:
                issues.append("關鍵字密度不足")
                suggestions.append(f"適當加入關鍵字: {', '.join(keywords)}")
        
        elif area == "讀者體驗":
            if "?" in content[:1000]:
                issues.append("開頭使用問句，可能降低專業感")
                suggestions.append("開頭直接給出價值主張")
            if content.count("你") > content.count("我們") * 3:
                issues.append("過度使用第二人稱")
                suggestions.append("平衡使用「你」和「我們」")
        
        elif area == "專業準確":
            vague_terms = ["可能", "也許", "應該", "感覺"]
            for term in vague_terms:
                if term in content:
                    issues.append(f"使用不確定詞語「{term}」")
                    suggestions.append(f"用更精確的表達取代「{term}」")
        
        return issues, suggestions
    
    def _generate_comment(self, score, issues):
        """生成總評"""
        if score >= 90:
            return "品質優秀，小修即可發布"
        elif score >= 75:
            return "品質良好，建議針對性改進"
        elif score >= 60:
            return "品質尚可，需要明顯改進"
        else:
            return "品質不足，建議大幅修改"

# 定義評價者角色
REVIEWERS = [
    ArticleReviewer("🔍 技術審查員", ["技術深度", "專業準確"]),
    ArticleReviewer("📐 結構設計師", ["結構邏輯", "讀者體驗"]),
    ArticleReviewer("💼 實用主義者", ["實用價值", "SEO優化"]),
    ArticleReviewer("🎯 內容策略師", ["SEO優化", "讀者體驗", "技術深度"]),
    ArticleReviewer("⚖️ 品質總監", ["技術深度", "結構邏輯", "實用價值", "專業準確"])
]

def iterative_article_optimization(title, initial_content, max_iterations=5, min_score=85):
    """
    迭代優化文章
    
    Args:
        title: 文章標題
        initial_content: 初稿內容
        max_iterations: 最大迭代次數（預設5次）
        min_score: 最低通過分數（預設85分）
    
    Returns:
        optimized_content: 優化後的內容
        review_history: 所有評價記錄
    """
    ensure_dirs()
    
    print("\n" + "="*70)
    print("🔄 AI 學院 - 對立評價文章優化系統")
    print("="*70)
    print(f"\n文章標題: {title}")
    print(f"迭代上限: {max_iterations} 次")
    print(f"通過門檻: {min_score} 分")
    
    current_content = initial_content
    review_history = []
    
    for iteration in range(1, max_iterations + 1):
        print(f"\n\n{'#'*70}")
        print(f"# 第 {iteration} 輪迭代")
        print(f"{'#'*70}")
        
        # 選擇評價者（輪流或依迭代次數）
        reviewer = REVIEWERS[(iteration - 1) % len(REVIEWERS)]
        
        # 執行評價
        review = reviewer.review(title, current_content, iteration)
        review_history.append(review)
        
        # 檢查是否達標
        if review['score'] >= min_score:
            print(f"\n✅ 達標！文章品質 {review['score']} 分，通過評價")
            break
        
        # 如果是最後一輪且未達標，仍然結束
        if iteration == max_iterations:
            print(f"\n⚠️  已達迭代上限，最終分數 {review['score']} 分")
            break
        
        # 生成改進建議（這裡模擬，實際應由AI生成）
        print(f"\n📝 根據評價生成改進版本...")
        current_content = simulate_improvement(current_content, review)
    
    # 保存評價記錄
    save_review_history(title, review_history)
    
    # 顯示最終結果
    final_score = review_history[-1]['score']
    print(f"\n\n{'='*70}")
    print("📊 優化完成報告")
    print(f"{'='*70}")
    print(f"迭代次數: {len(review_history)}")
    print(f"最終分數: {final_score}/100")
    print(f"評價者數: {len(set(r['reviewer'] for r in review_history))}")
    print(f"總問題數: {sum(len(r['issues']) for r in review_history)}")
    print(f"總建議數: {sum(len(r['suggestions']) for r in review_history)}")
    
    if final_score >= min_score:
        print(f"\n✅ 文章通過對立評價，品質優秀！")
    else:
        print(f"\n⚠️  文章未達標準，建議人工審核")
    
    return current_content, review_history

def simulate_improvement(content, review):
    """
    模擬改進文章（實際應由AI生成改進版本）
    這裡只是示範，實際使用時應呼叫GLM-4.7進行改寫
    """
    # 在實際實作中，這裡會呼叫AI模型進行改寫
    # 現在只是返回原內容並添加註解
    
    improvements = []
    if "內容過短" in str(review['issues']):
        improvements.append("\n<!-- [優化] 擴充技術細節 -->\n")
    if "缺乏程式碼" in str(review['issues']):
        improvements.append("\n```python\n# [優化] 添加程式範例\n```\n")
    
    return content + "\n".join(improvements)

def save_review_history(title, history):
    """保存評價記錄"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = re.sub(r'[^\w\s-]', '', title)[:30]
    filename = f"review_{safe_title}_{timestamp}.json"
    filepath = os.path.join(REVIEW_DIR, filename)
    
    data = {
        "title": title,
        "created_at": datetime.now().isoformat(),
        "iterations": len(history),
        "final_score": history[-1]['score'] if history else 0,
        "reviews": history
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 評價記錄已保存: {filepath}")

def main():
    """測試函數"""
    test_title = "如何开发 OpenClaw Skill"
    test_content = """
# 如何开发 OpenClaw Skill

## 前言
OpenClaw 是一個強大的 AI 代理框架...

## 步驟
1. 安裝環境
2. 編寫代碼
3. 測試發布

## 結論
這就是開發 Skill 的方法。
"""
    
    optimized, history = iterative_article_optimization(
        test_title, 
        test_content, 
        max_iterations=3,
        min_score=80
    )

if __name__ == "__main__":
    main()
