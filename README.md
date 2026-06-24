# guigui-agent-learn

个人学习 [Hello-Agents](https://github.com/datawhalechina/hello-agents)（Datawhale 社区《从零开始构建智能体》教程）的代码练习仓库。按章节整理了从基础概念到框架实战的 Agent 开发示例。

## 关于 Hello-Agents

[Hello-Agents](https://github.com/datawhalechina/hello-agents) 是 Datawhale 开源的系统性 AI 智能体学习教程，涵盖智能体原理、经典范式、主流框架以及自研 [HelloAgents](https://github.com/jjyaoao/helloagents) 框架。在线文档：[hello-agents.datawhale.cc](https://hello-agents.datawhale.cc/)

本仓库为跟随教程的**个人练习代码**，非官方仓库。

## 项目结构

```
guigui-agent-learn/
├── code/
│   ├── chapter1/          # 第一章：从零手写 ReAct 旅行助手
│   │   ├── main.py        # ReAct 主循环（Thought-Action-Observation）
│   │   ├── client.py      # OpenAI 兼容 LLM 客户端
│   │   └── tools.py       # 天气查询 & 景点推荐工具
│   │
│   ├── chapter2/          # 第二章：规则型智能体
│   │   └── ELIZA.py       # 经典 ELIZA 心理咨询对话机器人
│   │
│   ├── chapter4/          # 第四章：经典 Agent 范式
│   │   ├── client.py      # HelloAgentsLLM 流式客户端
│   │   ├── ReAct.py       # ReAct 范式（SerpApi 搜索）
│   │   ├── plan_solve.py  # Plan-and-Solve 范式（先规划后执行）
│   │   └── reflection.py  # Reflection 范式（执行-反思-优化循环）
│   │
│   ├── chapter6/          # 第六章：多智能体与框架
│   │   ├── CAMEL/
│   │   │   └── BookWriting.py    # CAMEL 角色扮演协作写书
│   │   └── Langgraph/
│   │       └── dialogue_system.py # LangGraph 搜索问答工作流
│   │
│   ├── chapter7/          # 第七章：基于 HelloAgents 框架扩展
│   │   ├── my_llm.py              # 自定义 LLM（支持 ModelScope）
│   │   ├── my_simple_agent.py     # 继承 SimpleAgent
│   │   ├── my_react_agent.py      # 继承 ReActAgent
│   │   ├── my_calculator_tool.py  # 自定义计算器工具
│   │   ├── my_main.py             # LLM 调用示例
│   │   ├── test_simple_agent.py   # SimpleAgent 测试
│   │   ├── test_react_agent.py    # ReActAgent 测试
│   │   ├── test_my_calculator.py  # 自定义工具测试
│   │   └── 范式.txt               # Agent 范式速查
│   │
│   └── chapter8/          # 第八章：综合实战
│       └── QA.py          # 基于 RAG + Memory 的 PDF 学习助手（Gradio UI）
│
├── requirements.txt
└── .gitignore
```

## 环境要求

- Python 3.10+
- 可访问的大语言模型 API（默认配置为[魔搭社区 ModelScope](https://modelscope.cn/) OpenAI 兼容接口）

## 快速开始

### 1. 克隆仓库

```bash
git clone <your-repo-url>
cd guigui-agent-learn
```

### 2. 创建虚拟环境并安装依赖

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

部分章节需要额外安装依赖，见下方「各章节说明」。

### 3. 配置环境变量

在项目根目录创建 `.env` 文件（已被 `.gitignore` 忽略）：

```env
# 大语言模型（魔搭 ModelScope 示例）
API_KEY=your_modelscope_token
BASE_URL=https://api-inference.modelscope.cn/v1
MODEL_ID=Qwen/Qwen3.5-35B-A3B

# 搜索工具（按需配置）
TAVILY_API_KEY=your_tavily_api_key
SERPAPI_API_KEY=your_serpapi_api_key
```

## 各章节说明

### Chapter 1 — 手写 ReAct 旅行助手

从零实现 Thought → Action → Observation 循环，演示工具调用与任务完成流程。

```bash
cd code/chapter1
pip install python-dotenv openai requests tavily-python
python main.py
```

- 天气查询：调用 [wttr.in](https://wttr.in/) API
- 景点推荐：调用 Tavily Search API（未配置密钥时自动降级为模拟数据）

### Chapter 2 — ELIZA 规则型智能体

基于正则规则与代词转换的经典对话机器人，无需 LLM。

```bash
cd code/chapter2
python ELIZA.py
```

输入 `quit` / `exit` / `bye` 退出对话。

### Chapter 4 — 经典 Agent 范式

| 文件 | 范式 | 说明 |
|------|------|------|
| `ReAct.py` | ReAct | 走一步看一步，结合 SerpApi 网页搜索 |
| `plan_solve.py` | Plan-and-Solve | 先由 Planner 拆解任务，再由 Executor 逐步执行 |
| `reflection.py` | Reflection | 执行 → 反思 → 优化迭代，用于代码生成场景 |

```bash
cd code/chapter4
pip install python-dotenv openai google-search-results
python ReAct.py
python plan_solve.py
python reflection.py
```

### Chapter 6 — 多智能体框架

**CAMEL 角色扮演**（心理学家 × 作家协作写书）：

```bash
cd code/chapter6/CAMEL
pip install python-dotenv colorama camel-ai
python BookWriting.py
```

**LangGraph 搜索工作流**（理解查询 → 搜索 → 生成答案）：

```bash
cd code/chapter6/Langgraph
pip install python-dotenv langchain-openai langgraph tavily-python google-search-results
python dialogue_system.py
```

### Chapter 7 — HelloAgents 框架扩展

在官方 `hello-agents` 框架基础上，练习继承与扩展：

| 组件 | 文件 | 功能 |
|------|------|------|
| 自定义 LLM | `my_llm.py` | 增加 ModelScope Provider 支持 |
| SimpleAgent | `my_simple_agent.py` | 支持工具调用的基础对话 Agent |
| ReActAgent | `my_react_agent.py` | 自定义 Prompt 的推理-行动 Agent |
| 自定义工具 | `my_calculator_tool.py` | 安全 AST 数学计算器 |

```bash
cd code/chapter7
python my_main.py
python test_simple_agent.py
python test_react_agent.py
python test_my_calculator.py
```

**Agent 范式速查**（详见 `范式.txt`）：

- **SimpleAgent**：基础对话，工具格式写入 System Prompt
- **ReActAgent**：Thought-Action-Observation 闭环
- **ReflectionAgent**：生成器-反思器对抗迭代
- **PlanAndSolveAgent**：先规划、后执行
- **FunctionCallAgent**：原生 Function Calling API

### Chapter 8 — PDF 智能学习助手

基于 `hello-agents` 的 `RAGTool` 和 `MemoryTool`，提供 Gradio Web 界面：

- 加载 PDF 文档并构建知识库
- 基于 RAG 的智能问答
- 学习历程记录与学习报告

```bash
cd code/chapter8
pip install gradio
python QA.py
```

## 依赖一览

`requirements.txt` 中列出了核心依赖：

```
agentscope
hello-agents==0.1.1
requests
numpy
```

各章节按需额外安装：

| 包名 | 使用章节 |
|------|----------|
| `python-dotenv` | chapter1, 4, 6, 7, 8 |
| `openai` | chapter1, 4, 7 |
| `tavily-python` | chapter1, 6 |
| `google-search-results` | chapter4, 6 |
| `colorama` | chapter6/CAMEL |
| `camel-ai` | chapter6/CAMEL |
| `langchain-openai`, `langgraph` | chapter6/Langgraph |
| `gradio` | chapter8 |

## 参考资料

- [Hello-Agents 官方仓库](https://github.com/datawhalechina/hello-agents)
- [Hello-Agents 在线教程](https://hello-agents.datawhale.cc/)
- [HelloAgents 框架](https://github.com/jjyaoao/helloagents)
- [魔搭社区 ModelScope](https://modelscope.cn/)
- [Tavily Search API](https://tavily.com/)
- [SerpApi](https://serpapi.com/)

## 许可

本仓库代码仅供个人学习使用。教程内容版权归 [Datawhale](https://github.com/datawhalechina) 社区所有。
