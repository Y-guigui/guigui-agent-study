from client import HelloAgentsLLM

def run_plan_and_solve_agent():
    """
    Plan-and-Solve 智能体的主运行逻辑
    """
    # 1. 初始化大模型客户端（自动加载环境变量）
    llm = HelloAgentsLLM()
    
    # 2. 模拟一个后续要让智能体解决的复杂问题
    # （这里只是一个基础示例，后续你会在这里写 Plan-and-Solve 的系统提示词和拆解步骤）
    messages = [
        {
            "role": "system", 
            "content": "你是一个资深的 AI Agent 架构师与计算机领域专家。请针对求职 AI 智能体开发岗位的同学，给出具体、系统且实用的学习计划，内容需包含从基础 LLM 调用到复杂 Agent 范式（如规划、记忆、工具调用）的演进。。"
        },
        {
            "role": "user", 
            "content": "我正在学习 github 的 hello-agent 项目，请告诉我如何系统地学习 Agent 开发？"
        }
    ]
    
    print("🚀 [Plan-and-Solve 智能体] 启动...")
    print("---------------------------------")
    
    # 3. 直接让大脑进行思考
    agent_response = llm.think(messages)
    
    print("---------------------------------")
    print("✅ 智能体任务执行完毕。")

if __name__ == '__main__':
    run_plan_and_solve_agent()