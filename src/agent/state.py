from typing import TypedDict, Annotated, List, Optional, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
import operator


class AgentState(TypedDict):
    """Agent 的全局状态"""
    # 消息历史（使用 add_messages reducer 自动追加）
    messages: Annotated[List[BaseMessage], add_messages]

    # 搜索相关
    search_queries: Annotated[List[str], operator.add]  # 搜索查询列表
    search_results: List[dict]  # 搜索结果
    relevant_docs: List[str]  # 相关文档

    # 控制流
    iteration: int  # 当前迭代次数
    max_iterations: int  # 最大迭代次数
    need_search: bool  # 是否需要搜索
    need_refine: bool  # 是否需要优化查询

    # 最终输出
    final_answer: Optional[str]
    sources: List[str]  # 信息来源