from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
import json
from typing import List, Dict


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """
    联网搜索工具，用于获取实时信息。

    Args:
        query: 搜索查询字符串
        max_results: 返回的最大结果数

    Returns:
        格式化的搜索结果
    """
    try:
        # 使用 DuckDuckGo（免费，无需 API Key）
        wrapper = DuckDuckGoSearchAPIWrapper(max_results=max_results)
        results = wrapper.results(query)

        formatted_results = []
        for i, result in enumerate(results, 1):
            formatted_results.append(
                f"{i}. 标题: {result.get('title', 'N/A')}\n"
                f"   链接: {result.get('link', 'N/A')}\n"
                f"   摘要: {result.get('snippet', 'N/A')}\n"
            )

        return "\n".join(formatted_results) if formatted_results else f"未找到关于 '{query}' 的结果"

    except Exception as e:
        return f"搜索出错: {str(e)}"


@tool
def calculate(expression: str) -> str:
    """
    计算数学表达式。

    Args:
        expression: 数学表达式，如 "2 + 3 * 4"

    Returns:
        计算结果
    """
    try:
        # 安全计算（仅允许基本运算）
        allowed_chars = set("0123456789+-*/(). ")
        if not all(c in allowed_chars for c in expression):
            return "错误：表达式包含不允许的字符"

        result = eval(expression, {"__builtins__": {}}, {})
        return f"{expression} = {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


@tool
def query_knowledge_base(query: str) -> str:
    """
    查询内部知识库（模拟 RAG）。

    Args:
        query: 查询问题

    Returns:
        相关知识
    """
    # 模拟知识库
    knowledge_base = {
        "langchain": "LangChain 是一个用于开发由语言模型驱动的应用程序的框架。",
        "langgraph": "LangGraph 是 LangChain 的扩展，用于构建有状态的、多角色的LLM应用程序，支持循环和条件分支。",
        "agent": "Agent 是能自主决策并使用工具的LLM系统，可以理解用户意图并执行相应操作。",
    }

    # 简单关键词匹配
    for key, value in knowledge_base.items():
        if key.lower() in query.lower():
            return f"知识库中找到相关信息：{value}"

    return "知识库中未找到相关信息。"


# 工具列表
tools = [web_search, calculate, query_knowledge_base]