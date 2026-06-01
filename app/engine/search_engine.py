"""联网搜索引擎 - DuckDuckGo 免费搜索"""
import logging
from ddgs import DDGS

logger = logging.getLogger(__name__)


class SearchEngine:
    """联网搜索，不需要 API Key"""

    def search(self, query: str, max_results: int = 5) -> list[dict]:
        """搜索并返回结果"""
        try:
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "body": r.get("body", ""),
                        "href": r.get("href", ""),
                    })
            logger.info(f"搜索 '{query[:30]}' -> {len(results)} 条结果")
            return results
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []

    def search_formatted(self, query: str, max_results: int = 5) -> str:
        """搜索并返回格式化文本，可直接注入系统提示词"""
        results = self.search(query, max_results)
        if not results:
            return f"搜索「{query}」没有找到结果。"

        lines = [f'搜索「{query}」的结果：', '']
        for i, r in enumerate(results, 1):
            title = r["title"][:80]
            body = r["body"][:200]
            lines.append(f"{i}. {title}")
            lines.append(f"   {body}")
            lines.append("")
        return '\n'.join(lines)
