from client import HelloAgentsLLM
import os
import ast
from dotenv import load_dotenv
from typing import List, Dict

# =====================================================================
# Plan-and-Solve 范式 (先谋后动)
# 流程完全解耦为**规划（Planning）与执行（Solving）**两个独立阶段。
# =====================================================================


PLANNER_PROMPT_TEMPLATE = """
你是一个顶级的AI规划专家。你的任务是将用户提出的复杂问题分解成一个由多个简单步骤组成的行动计划。
请确保计划中的每个步骤都是一个独立的、可执行的子任务，并且严格按照逻辑顺序排列。
你的输出必须是一个Python列表，其中每个元素都是一个描述子任务的字符串。

问题: {question}

请严格按照以下格式输出你的计划,```python与```作为前后缀是必要的:
```python
["步骤1", "步骤2", "步骤3", ...]
```
"""
class Planner:
    def __init__(self, llm_client: HelloAgentsLLM):
        self.llm_client = llm_client    

    def plan(self, question: str) -> list[str]:
        """
        根据用户问题生成一个行动计划。
        """
        prompt = PLANNER_PROMPT_TEMPLATE.format(question=question)
        
        # 为了生成计划，我们构建一个简单的消息列表
        messages = [{"role": "user", "content": prompt}]
        
        print("--- 正在生成计划 ---")
        response_text = self.llm_client.think(messages=messages, temperature=0) or ""
        print(f"计划已生成:\n{response_text}")
        
        try:
            plan_str = response_text.split("```python")[1].split("```")[0].strip()
            plan = ast.literal_eval(plan_str)
            return plan if isinstance(plan, list) else []
        except Exception as e:
            print(f"解析计划时出错: {e}")
            return []

EXECUTOR_PROMPT_TEMPLATE = """
你是一位顶级的AI执行专家。你的任务是严格按照给定的计划，一步步地解决问题。
你将收到原始问题、完整的计划、以及到目前为止已经完成的步骤和结果。
请你专注于解决“当前步骤”，并仅输出该步骤的最终答案，不要输出任何额外的解释或对话。

# 原始问题:
{question}

# 完整计划:
{plan}

# 历史步骤与结果:
{history}

# 当前步骤:
{current_step}

请仅输出针对“当前步骤”的回答:
"""

class Executor:
    def __init__(self, llm_client: HelloAgentsLLM):
        self.llm_client = llm_client

    def execute(self, question: str, plan: list[str]) -> str:
        """
        根据计划，逐步执行并解决问题。
        """
        history = "" # 用于存储历史步骤和结果的字符串
        final_answer = ""
        log_records = []

        print("\n--- 正在执行计划 ---")
        
        for i, step in enumerate(plan):
            print(f"\n-> 正在执行步骤 {i+1}/{len(plan)}: {step}")
            
            prompt = EXECUTOR_PROMPT_TEMPLATE.format(
                question=question,
                plan=plan,
                history=history if history else "无", # 如果是第一步，则历史为空
                current_step=step
            )
            
            messages = [{"role": "user", "content": prompt}]
            
            response_text = self.llm_client.think(messages=messages) or ""
            
            # 更新历史记录，为下一步做准备
            history += f"步骤 {i+1}: {step}\n结果: {response_text}\n\n"
            final_answer = response_text
        
            step_log = f"步骤 {i}: {step}\n运行结果: {final_answer}\n" + "-"*30
            log_records.append(step_log)
            print(f"步骤 {i} 已完成，结果: {final_answer}")
            
        full_history_log = "\n".join(log_records)
        return final_answer, full_history_log


class PlanAndSolveAgent:
    def __init__(self, llm_client: HelloAgentsLLM):
        """
        初始化智能体，同时创建规划器和执行器实例。
        """
        self.llm_client = llm_client
        self.planner = Planner(self.llm_client)
        self.executor = Executor(self.llm_client)

    def run(self, question: str, output_file: str = "agent_result.txt"):
        """
        运行智能体的完整流程:先规划，后执行。
        """
        print(f"\n--- 开始处理问题 ---\n问题: {question}")
    
        plan = self.planner.plan(question)
        if not plan:
            print("\n--- 任务终止 --- \n无法生成有效的行动计划。")
            return
            
        final_answer, full_history_log = self.executor.execute(question, plan)
        print(f"\n--- 任务完成 ---\n最终答案: {final_answer}")
        
        # 1. 动态获取当前脚本 (plan_solve.py) 所在的绝对目录 (即 chapter4 文件夹)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 2. 将输出文件名拼接到这个目录下
        final_output_path = os.path.join(current_dir, output_file)
        
        try:
            with open(final_output_path, "w", encoding="utf-8") as f:
                f.write(f"=========================================\n")
                f.write(f"原始问题:\n{question}\n\n")
                f.write(f"拆解出来的行动计划:\n{plan}\n\n")
                f.write(f"详细执行链条历史:\n{full_history_log}\n\n")
                f.write(f"最终综合答案:\n{final_answer}\n")
                f.write(f"=========================================\n")
            print(f"\n提示: 已将完整无损的任务报告安全保存到了文件: {os.path.abspath(final_output_path)}")
        except Exception as e:
            print(f"写入文件时出错: {e}")

if __name__ == '__main__':
    try:
        llm_client = HelloAgentsLLM()
        agent = PlanAndSolveAgent(llm_client)

        question = "一个水果店周一卖出了15个苹果。周二卖出的苹果数量是周一的两倍。周三卖出的数量比周二少了5个。请问这三天总共卖出了多少个苹果？"
        agent.run(question)
        
    except Exception as e:
        print(e)