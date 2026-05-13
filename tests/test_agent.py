import pytest
from src.agent.graph import SearchAgent


def test_basic_query():
    agent = SearchAgent(max_iterations=2)
    app = agent.compile()

    result = app.invoke({
        "messages": [("user", "2+2等于多少？")],
        "iteration": 0,
        "max_iterations": 2,
        "search_queries": [],
        "search_results": [],
        "relevant_docs": [],
        "need_search": False,
        "need_refine": False,
        "final_answer": None,
        "sources": []
    })

    assert "4" in result.get('final_answer', '')


def test_search_tool():
    agent = SearchAgent()
    nodes = agent.nodes

    # 测试工具调用
    result = nodes.tool_executor.invoke({
        "name": "calculate",
        "args": {"expression": "10*5"},
        "id": "test"
    })

    assert "50" in str(result)