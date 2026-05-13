from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import ToolNode  # 修改这行
from .state import AgentState
from .tools import tools
from typing import Literal, Dict, Any
import json


class AgentNodes:
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0):
        """初始化 LLM 和工具执行器"""
        from langchain_core.messages import SystemMessage

        # 使用 DeepSeek API（修改这里）
        self.llm = ChatOpenAI(
            model="deepseek-chat",  # 或 "deepseek-v4-pro"
            temperature=temperature,
            openai_api_key="sk-your-actual-deepseek-api-key-here",  # 替换成你的 API Key
            base_url="https://api.deepseek.com"
        )

        # 使用新的 ToolNode
        self.tool_node = ToolNode(tools)
        self.tools = tools
        self.tools_by_name = {tool.name: tool for tool in tools}

        # 绑定工具的 LLM
        self.llm_with_tools = self.llm.bind_tools(tools)

    def agent_node(self, state: AgentState) -> Dict[str, Any]:
        """
        Agent 决策节点：决定下一步做什么
        """
        print(f"\n🤔 Agent 决策中... (迭代 {state['iteration'] + 1}/{state['max_iterations']})")

        # 获取消息历史
        messages = state['messages']

        # 系统提示词
        system_prompt = """你是一个智能研究助手。你可以使用以下工具：
        - web_search: 搜索实时信息
        - calculate: 进行数学计算
        - query_knowledge_base: 查询内部知识库

        策略：
        1. 如果问题需要实时信息（新闻、股票、天气等），使用 web_search
        2. 如果需要数学计算，使用 calculate
        3. 如果关于框架基础知识，先查知识库
        4. 如果已经有足够信息，直接回答用户

        请合理规划工具调用顺序。"""

        # 构建消息
        from langchain_core.messages import SystemMessage
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=system_prompt)] + messages

        # 调用 LLM
        response = self.llm_with_tools.invoke(messages)

        # 检查是否有工具调用
        has_tools = hasattr(response, 'tool_calls') and response.tool_calls

        return {
            "messages": [response],
            "need_search": has_tools,
            "iteration": state['iteration'] + 1
        }

    def tool_node(self, state: AgentState) -> Dict[str, Any]:
        """
        执行工具节点
        """
        print("🔧 执行工具调用...")

        # 使用 ToolNode 自动处理
        result = self.tool_node.invoke(state)

        # 提取搜索查询（用于记录）
        search_queries = []
        last_message = state['messages'][-1]
        if hasattr(last_message, 'tool_calls'):
            for tool_call in last_message.tool_calls:
                if tool_call.get('name') == 'web_search':
                    search_queries.append(tool_call.get('args', {}).get('query', ''))

        # 合并结果
        if isinstance(result, dict):
            result['search_queries'] = search_queries
        else:
            result = {
                "messages": result,
                "search_queries": search_queries
            }

        return result

    def should_continue(self, state: AgentState) -> Literal["tools", "refine", "end"]:
        """
        决策路由：判断下一步去哪里
        """
        last_message = state['messages'][-1]

        # 检查是否达到最大迭代次数
        if state['iteration'] >= state['max_iterations']:
            print("⚠️  达到最大迭代次数，强制结束")
            return "end"

        # 检查是否有工具调用
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "tools"

        # 检查答案质量（简单启发式）
        if hasattr(last_message, 'content') and len(last_message.content) < 50:
            print("📝 答案过短，可能需要优化查询")
            return "refine"

        return "end"

    def refine_node(self, state: AgentState) -> Dict[str, Any]:
        """
        查询优化节点：当搜索结果不理想时，优化查询
        """
        print("🎯 优化搜索查询...")

        # 获取原始问题
        original_question = ""
        for msg in state['messages']:
            if hasattr(msg, 'type') and msg.type == 'human':
                original_question = msg.content
                break

        # 准备搜索结果摘要
        search_summary = ""
        search_results = state.get('search_results', [])
        for i, result in enumerate(search_results[:2]):
            search_summary += f"结果{i + 1}: {str(result)[:200]}\n"

        # 使用字符串格式化避免 f-string 嵌套
        refine_prompt_text = f"""原问题: {original_question}

    之前的搜索结果摘要: 
    {search_summary}

    请生成一个优化后的搜索查询（只返回查询字符串）:"""

        refine_prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个查询优化专家。基于用户的问题和之前的搜索结果，生成一个更精确的搜索查询。"),
            ("human", refine_prompt_text)
        ])

        chain = refine_prompt | self.llm
        refined_query = chain.invoke({}).content.strip()

        print(f"   优化后查询: {refined_query}")

        # 创建新的消息来触发新的搜索
        tool_message = AIMessage(
            content="",
            tool_calls=[{
                "name": "web_search",
                "args": {"query": refined_query},
                "id": "refined_search"
            }]
        )

        return {
            "messages": [tool_message],
            "need_refine": True,
            "search_queries": [refined_query]
        }

    def finalize_node(self, state: AgentState) -> Dict[str, Any]:
        """
        最终生成节点：整合所有信息，生成最终答案
        """
        print("✨ 生成最终答案...")

        # 提取所有搜索结果和消息历史
        messages = state['messages']

        # 收集来源
        sources = []
        for query in state.get('search_queries', []):
            sources.append(f"网页搜索: {query}")

        # 准备对话历史文本（避免 f-string 嵌套问题）
        conversation_text = ""
        for msg in messages:
            if hasattr(msg, 'type') and hasattr(msg, 'content'):
                if msg.type == 'human':
                    conversation_text += f"用户: {msg.content}\n"
                elif msg.type == 'ai':
                    conversation_text += f"助手: {msg.content}\n"
                elif msg.type == 'tool':
                    conversation_text += f"工具结果: {msg.content}\n"
            elif hasattr(msg, 'content'):
                conversation_text += f"{msg.content}\n"

        # 使用字符串格式化而不是 f-string 嵌套
        human_prompt = f"""对话历史: 
    {conversation_text}

    请给出最终答案:"""

        final_prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个研究助手。请基于以下对话历史，给出一个全面、准确、有条理的最终答案。请列出你使用的信息源。"),
            ("human", human_prompt)
        ])

        chain = final_prompt | self.llm
        final_answer = chain.invoke({}).content

        return {
            "final_answer": final_answer,
            "sources": sources
        }