import asyncio
from dotenv import load_dotenv
from src.agent.graph import SearchAgent
import os

load_dotenv()


async def main():
    """主函数"""
    # 1. 初始化 Agent
    agent = SearchAgent(max_iterations=3)
    app = agent.compile()

    print("=" * 60)
    print("🤖 智能搜索 Agent 已启动")
    print("=" * 60)

    # 2. 示例查询
    test_queries = [
        "LangChain 和 LangGraph 有什么区别？请搜索最新信息。",
        "计算一下 (123 + 456) * 789 的结果",
        "今天的天气怎么样？",  # 需要联网搜索
        "什么是 AI Agent？",  # 可以先查知识库
    ]

    for query in test_queries:
        print(f"\n📝 用户问题: {query}")
        print("-" * 60)

        # 非流式调用
        result = app.invoke({
            "messages": [("user", query)],
            "iteration": 0,
            "max_iterations": 3,
            "search_queries": [],
            "search_results": [],
            "relevant_docs": [],
            "need_search": False,
            "need_refine": False,
            "final_answer": None,
            "sources": []
        })

        # 输出结果
        print(f"\n✅ 最终答案:\n{result.get('final_answer', '未生成答案')}")
        if result.get('sources'):
            print(f"\n📚 信息来源:")
            for source in result['sources']:
                print(f"   - {source}")
        print("=" * 60)


async def interactive_mode():
    """交互式模式"""
    agent = SearchAgent(max_iterations=5)
    app = agent.compile()

    print("=" * 60)
    print("🤖 智能搜索 Agent - 交互式模式")
    print("输入 'quit' 退出，输入 'reset' 重置对话")
    print("=" * 60)

    thread_id = "user_session_1"

    while True:
        user_input = input("\n🧑 你: ").strip()

        if user_input.lower() == 'quit':
            print("👋 再见！")
            break
        elif user_input.lower() == 'reset':
            thread_id = f"user_session_{id(user_input)}"
            print("✅ 对话已重置")
            continue

        print("\n🤖 Agent: ", end="", flush=True)

        # 流式输出
        async for event in agent.stream(user_input, thread_id):
            if event['node'] == 'agent' and 'messages' in event['output']:
                last_msg = event['output']['messages'][-1]
                if hasattr(last_msg, 'content') and last_msg.content:
                    print(f"\n[思考] {last_msg.content[:100]}...")
            elif event['node'] == 'tools':
                print("[执行工具]")
            elif event['node'] == 'finalize':
                answer = event['output'].get('final_answer', '')
                print(f"\n{answer}")

        print()  # 换行


if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())

    # 或运行交互式模式
    # asyncio.run(interactive_mode())