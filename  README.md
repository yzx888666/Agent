# 🔍 SmartSearch Agent

> 一个基于 LangChain 和 LangGraph 构建的智能搜索引擎 Agent，能够自主决策、调用工具、循环优化查询结果。

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1.0+-green.svg)](https://www.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2.0+-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-API-purple.svg)](https://platform.deepseek.com/)

## ✨ 核心特性

- 🧠 **自主决策**：Agent 能够分析用户意图，决定是否需要调用工具
- 🔧 **多工具支持**：联网搜索、数学计算、知识库查询
- 🔄 **循环优化**：搜索结果不理想时自动优化查询并重试
- 🛡️ **安全防护**：最大迭代次数限制，防止死循环
- 📝 **来源追溯**：最终答案附带信息来源
- 💾 **状态管理**：支持多轮对话记忆（可选）

## 🏗️ 系统架构