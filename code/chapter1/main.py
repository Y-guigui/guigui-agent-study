import os
import re
from dotenv import load_dotenv
from client import OpenAICompatibleClient
from tools import available_tools
load_dotenv()  # 加载 .env 文件中的环境变量


# ==========================================
# 1. 核心配置区域（请根据你的 FreeModel 账户信息填写）
# ==========================================
# freemodel
"""
# API_KEY = os.getenv("MODEL_SCOPE_API_KEY_freemodel", "YOUR_API_KEY")
# BASE_URL = "https://api.freemodel.dev/v1"  
# MODEL_ID = "gpt-5.5"  # 👈 可以选择 gpt-4o, claude-3-5-sonnet 等支持的通用模型名称
# os.environ['TAVILY_API_KEY'] = "YOUR_TAVILY_API_KEY"# 配置 Tavily 搜索密钥（若暂无，代码中已写好降级模拟机制，不会报错）
"""

# 魔搭访问令牌
API_KEY = os.getenv("MODEL_SCOPE_API_KEY_mota", "YOUR_API_KEY")
BASE_URL = "https://api-inference.modelscope.cn/v1"  
MODEL_ID = "Qwen/Qwen3.5-35B-A3B"  
os.environ['TAVILY_API_KEY'] = "YOUR_TAVILY_API_KEY"

# 初始化我们的大模型客户端
llm = OpenAICompatibleClient(model=MODEL_ID, api_key=API_KEY, base_url=BASE_URL)


# ==========================================
# 2. 智能体系统提示词（AGENT_SYSTEM_PROMPT）
# ==========================================
AGENT_SYSTEM_PROMPT = """
你是一个智能旅行助手。你的任务是分析用户的请求，并使用可用工具一步步地解决问题。

# 可用工具:
- `get_weather(city: str)`: 查询指定城市的实时天气。
- `get_attraction(city: str, weather: str)`: 根据城市和天气搜索推荐的旅游景点。

# 输出格式要求:
你的每次回复必须严格遵循以下格式，包含一对 Thought 和 Action：

Thought: [你的思考过程和下一步计划]
Action: [你要执行的具体行动]

Action的格式必须是以下之一：
1. 调用工具：function_name(arg_name="arg_value")
2. 结束任务：Finish[最终答案]

# 重要提示:
- 每次只输出一对 Thought-Action
- Action 必须在同一行，不要换行
- 当收集到足够信息可以回答用户问题时，必须使用 Action: Finish[最终答案] 格式结束

请开始吧！
"""

# ==========================================
# 3. 运行主循环 (ReAct Engine)
# ==========================================
def run_agent():
    user_prompt = "你好，请帮我查询一下今天银川的天气，然后根据天气推荐一个合适的旅游景点。"
    
    # 记忆体：用于滚动记录所有的对话上下文、工具执行结果
    prompt_history = [f"用户请求: {user_prompt}"]

    print(f"🚀 [用户输入]: {user_prompt}")
    print("=" * 50)

    # 设置最大循环次数为 5 次，防止模型陷入死循环（比如工具一直报错时）
    for i in range(5):
        print(f"\n🔄 --- 【循环第 {i+1} 轮】 ---")
        
        # 3.1 组装全部历史上下文发送给大模型
        full_prompt = "\n".join(prompt_history)
        
        # 3.2 大模型思考（Thought）并决定行动（Action）
        llm_output = llm.generate(full_prompt, system_prompt=AGENT_SYSTEM_PROMPT)
        
        # 截断可能多出的重复 Thought-Action
        match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)', llm_output, re.DOTALL)
        if match:
            truncated = match.group(1).strip()
            if truncated != llm_output.strip():
                llm_output = truncated
        
        print(f"🤖 [模型输出]:\n{llm_output}\n")
        prompt_history.append(llm_output)
        
        # 3.3 解析 Action 字段
        action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
        if not action_match:
            observation = "错误: 未能解析到 Action 字段。请确保你的回复严格遵循 'Thought: ... Action: ...' 的格式。"
            observation_str = f"Observation: {observation}"
            prompt_history.append(observation_str)
            continue
            
        action_str = action_match.group(1).strip()

        # 情况 A：模型认为任务已完成，输出最终答案
        if action_str.startswith("Finish"):
            final_answer_match = re.match(r"Finish\[(.*)\]", action_str, re.DOTALL)
            if final_answer_match:
                final_answer = final_answer_match.group(1)
                print(f"🎉 【任务完美达成！】最终答案:\n{final_answer}")
            else:
                print(f"🎉 【任务完成】: {action_str}")
            break
        
        # 情况 B：模型决定调用工具
        try:
            tool_name = re.search(r"(\w+)\(", action_str).group(1)
            args_str = re.search(r"\((.*)\)", action_str).group(1)
            # 使用正则抓取 key="value" 形式的参数并转成 Python 字典
            kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_str))
        except Exception as e:
            observation = f"错误: Action 格式解析失败，请确保格式为 function_name(arg_name=\"value\")。报错原因: {e}"
            observation_str = f"Observation: {observation}"
            print(f"⚙️ [工具执行结果]: {observation_str}")
            prompt_history.append(observation_str)
            continue

        # 3.4 执行具体的 Python 工具逻辑（Observation）
        if tool_name in available_tools:
            # 优雅地捕捉 Tavily 未配置时的报错，进行 Mock 降级，以便测试主循环
            if tool_name == "get_attraction" and os.environ.get('TAVILY_API_KEY') == "YOUR_TAVILY_API_KEY":
                observation = f"【模拟搜索结果】由于未配置真实的 TAVILY_API_KEY，系统自动触发降级模拟。对于{kwargs.get('city', '北京')}在{kwargs.get('weather', 'Sunny')}天气下的推荐：强烈建议游览颐和园，晴天里昆明湖波光粼粼，佛香阁视野极佳；此外也推荐去故宫，红墙金瓦在阳光下非常出片。"
            else:
                observation = available_tools[tool_name](**kwargs)
        else:
            observation = f"错误: 未定义的工具 '{tool_name}'"

        observation_str = f"Observation: {observation}"
        print(f"⚙️ [工具执行结果]:\n{observation_str}")
        print("-" * 50)
        
        # 将工具返回的结果喂回记忆体，供下一轮循环大模型参考
        prompt_history.append(observation_str)

if __name__ == "__main__":
    run_agent()