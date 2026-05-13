from langchain.tools import tool


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """联网搜索工具"""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        formatted = []
        for i, r in enumerate(results, 1):
            formatted.append(
                f"{i}. {r.get('title', 'N/A')}\n"
                f"   {r.get('body', 'N/A')[:200]}\n"
            )
        return "\n".join(formatted) if formatted else f"未找到: {query}"
    except ImportError:
        return "请安装: pip install duckduckgo-search"
    except Exception as e:
        return f"搜索错误: {e}"