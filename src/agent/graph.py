from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from .state import AgentState
from .nodes import AgentNodes
from typing import Literal


class SearchAgent:
    def __init__(self, max_iterations: int = 5):
        """初始化搜索 Agent"""
        self.nodes = AgentNodes()
        self.max_iterations = max_iterations
        self.graph = self._build_graph()
        self.app = None

    def _build_graph(self) -> StateGraph:
        """构建 LangGraph 工作流"""
        # 1. 创建状态图
        workflow = StateGraph(AgentState)

        # 2. 添加节点
        workflow.add_node("agent", self.nodes.agent_node)
        workflow.add_node("tools", self.nodes.tool_node)
        workflow.add_node("refine", self.nodes.refine_node)
        workflow.add_node("finalize", self.nodes.finalize_node)

        # 3. 设置入口点
        workflow.set_entry_point("agent")

        # 4. 添加条件边（从 agent 出发）
        workflow.add_conditional_edges(
            "agent",
            self.nodes.should_continue,
            {
                "tools": "tools",
                "refine": "refine",
                "end": "finalize"
            }
        )

        # 5. 添加普通边
        workflow.add_edge("tools", "agent")  # 工具执行后回到 agent
        workflow.add_edge("refine", "tools")  # 优化后执行工具
        workflow.add_edge("finalize", END)  # 最终节点结束

        return workflow

    def compile(self):
        """编译 Graph"""
        # 暂时不使用 checkpointer 避免配置问题
        self.app = self.graph.compile()
        return self.app

    async def stream(self, user_input: str, thread_id: str = "default"):
        """流式运行 Agent"""
        if not self.app:
            self.compile()

        initial_state = {
            "messages": [("user", user_input)],
            "search_queries": [],
            "search_results": [],
            "relevant_docs": [],
            "iteration": 0,
            "max_iterations": self.max_iterations,
            "need_search": False,
            "need_refine": False,
            "final_answer": None,
            "sources": []
        }

        # 流式输出
        async for event in self.app.astream(initial_state):
            for node_name, node_output in event.items():
                yield {
                    "node": node_name,
                    "output": node_output
                }