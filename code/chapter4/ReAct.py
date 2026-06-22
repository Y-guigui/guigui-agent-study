# code/chapter4/react.py
import os
import re
from serpapi import SerpApiClient
from dotenv import load_dotenv
from typing import Dict, Any, List

# 引入我们上一节在同级目录下写好的客户端
from client import HelloAgentsLLM

load_dotenv()

# ==========================================
# ReAct 范式 (走一步，看一步)
# 思考和行动融为一体。大模型在每一轮里临场决定是去调用工具还是得出最终答案。
# ==========================================

def search(query: str) -> str:
    """
    基于 SerpApi 的真实网页搜索工具。
    """
    print(f"🔍 正在执行 [SerpApi] 网页搜索: {query}")
    try:
        api_key = os.getenv("SERPAPI_API_KEY")
        if not api_key:
            return "错误: SERPAPI_API_KEY 未在 .env 文件中配置。"

        params = {
            "engine": "google",
            "q": query,
            "api_key": api_key,
            "gl": "cn",      # 国家代码
            "hl": "zh-cn",   # 语言代码
        }
        
        client = SerpApiClient(params)
        results = client.get_dict()
        
        # 智能解析: 优先寻找最直接的答案
        if "answer_box_list" in results:
            return "\n".join(results["answer_box_list"])
        if "answer_box" in results and "answer" in results["answer_box"]:
            return results["answer_box"]["answer"]
        if "knowledge_graph" in results and "description" in results["knowledge_graph"]:
            return results["knowledge_graph"]["description"]
        if "organic_results" in results and results["organic_results"]:
            # 如果没有直接答案，则返回前三个常规结果的摘要
            snippets = [
                f"[{i+1}] {res.get('title', '')}\n{res.get('snippet', '')}"
                for i, res in enumerate(results["organic_results"][:3])
            ]
            return "\n\n".join(snippets)
        
        return f"对不起，没有找到关于 '{query}' 的信息。"
    except Exception as e:
        return f"搜索时发生错误: {e}"


class ToolExecutor:
    """
    工具执行器，负责注册、查询和调度工具。
    """
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def registerTool(self, name: str, description: str, func: callable):
        self.tools[name] = {"description": description, "func": func}
        print(f"工具 '{name}' 已注册。")

    def getTool(self, name: str) -> callable:
        return self.tools.get(name, {}).get("func")

    def getAvailableTools(self) -> str:
        return "\n".join([f"- {name}: {info['description']}" for name, info in self.tools.items()])


# ==========================================
# 2. ReAct 提示词模板 (4.2.3 节)
# ==========================================

REACT_PROMPT_TEMPLATE = """
请注意，你是一个有能力调用外部工具的智能助手。

可用工具如下:
{tools}

请严格按照以下格式进行回应，每次回复必须包含且仅包含一对 Thought 和 Action，不要自己编造 Observation:

Thought: 你的思考过程，用于分析问题、拆解任务和规划下一步行动。
Action: 你决定采取的行动，必须是以下格式之一:
- `{{tool_name}}[{{tool_input}}]`: 调用一个可用工具，例如 Search[华为最新手机]。
- `Finish[最终答案]`: 当你收集到足够的信息，能够回答用户的最终问题时，你必须在 Action: 字段后使用 Finish[最终答案] 来输出最终答案。

现在，请开始解决以下问题:
Question: {question}
History: {history}
"""

# ==========================================
# 3. ReAct Agent 核心类实现
# ==========================================

class ReActAgent:
    def __init__(self, llm_client: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 2):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []

    def _parse_output(self, text: str):
        """解析LLM的输出，提取Thought和Action。"""
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL)
        action_match = re.search(r"Action:\s*(.*?)$", text, re.DOTALL)
        
        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    def _parse_action(self, action_text: str):
        """解析Action字符串，提取工具名称和输入。例如从 Search[华为] 提取 Search 和 华为"""
        match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
        if match:
            return match.group(1), match.group(2)
        return None, None

    def run(self, question: str):
        self.history = [] # 运行前重置历史
        current_step = 0

        while current_step < self.max_steps:
            current_step += 1
            print(f"\n--- 🔄 【ReAct 循环第 {current_step} 步】 ---")

            # 1. 组装当前这一轮的完整提示词
            tools_desc = self.tool_executor.getAvailableTools()
            history_str = "\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )

            # 2. 调用 LLM（注意：思考长任务时 temperature 必须设为 0）
            messages = [{"role": "user", "content": prompt}]
            response_text = self.llm_client.think(messages=messages, temperature=0)
            
            if not response_text:
                print("❌ 错误: LLM 未能返回有效响应。")
                break

            # 3. 解析大模型的文本意图
            thought, action = self._parse_output(response_text)
            if thought:
                print(f"🤔 [思考]: {thought}")

            if not action:
                print("⚠️ 警告: 未能解析出有效的 Action，流程终止。")
                break

            # 4. 判断大模型是否宣告任务结束
            if action.startswith("Finish"):
                final_answer_match = re.match(r"Finish\[(.*)\]", action, re.DOTALL)
                final_answer = final_answer_match.group(1) if final_answer_match else action
                print(f"\n🎉 【任务完美达成！】最终答案:\n{final_answer}")
                return final_answer
            
            # 5. 提取工具名称和输入参数，并执行真实 Python 函数
            tool_name, tool_input = self._parse_action(action)
            print(f"🎬 [行动]: 调用工具 {tool_name}, 输入参数: {tool_input}")
            
            tool_function = self.tool_executor.getTool(tool_name)
            if not tool_function:
                observation = f"错误: 未找到名为 '{tool_name}' 的工具。"
            else:
                observation = tool_function(tool_input) # 🚀 真正替大模型去执行搜索
            
            print(f"👀 [观察结果]:\n{observation}")
            
            # 6. 🧠 灌回记忆闭环：将本轮的 Action 和 Observation 塞入历史记录
            self.history.append(f"Thought: {thought}")
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")

        print("\n❌ 已达到最大步数限制，流程强制终止。")
        return None

# ==========================================
# 4. 主运行入口
# ==========================================
if __name__ == '__main__':
    print("🤖 初始化 ReAct 智能体系统...")
    
    # 初始化大模型客户端
    llm_client = HelloAgentsLLM()
    
    # 初始化工具箱并注册搜索工具
    executor = ToolExecutor()
    search_description = "一个网页搜索引擎。当你需要回答关于时事、事实以及在你的知识库中找不到的信息时，应使用此工具。"
    executor.registerTool("Search", search_description, search)
    
    # 实例化智能体
    agent = ReActAgent(llm_client, executor)
    
    # 提出一个有时效性的、需要联网的问题
    test_question = "给我6000块推荐的联想拯救者系列的笔记本电脑的配置？"
    agent.run(test_question)