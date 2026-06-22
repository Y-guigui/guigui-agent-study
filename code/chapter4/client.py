# code/chapter4/client.py
import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict

# 加载 .env 文件中的环境变量
load_dotenv()

class HelloAgentsLLM:
    """
    定制的 LLM 客户端，用于调用任何兼容 OpenAI 接口的服务，并默认使用流式响应。
    """
    def __init__(self, model: str = None, apiKey: str = None, baseUrl: str = None, timeout: int = None):
        """
        初始化客户端。优先使用传入参数，如果未提供，则从 .env 环境变量加载。
        """
        # 🌟 这里的 Key 已经完全适配了你 .env 中的变量名
        self.model = model or os.getenv("MODEL_ID")
        apiKey = apiKey or os.getenv("API_KEY")
        baseUrl = baseUrl or os.getenv("BASE_URL")
        timeout = timeout or int(os.getenv("LLM_TIMEOUT", 60))
        
        if not all([self.model, apiKey, baseUrl]):
            raise ValueError("模型ID (MODEL_ID)、API密钥 (API_KEY) 和服务地址 (BASE_URL) 必须被提供或在 .env 文件中定义。")

        self.client = OpenAI(api_key=apiKey, base_url=baseUrl, timeout=timeout)

    def think(self, messages: List[Dict[str, str]], temperature: float = 0) -> str:
        """
        调用大语言模型进行思考，并返回其响应（流式打印）。
        """
        print(f"🧠 正在调用 {self.model} 模型...")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=True,  # 开启流式传输
            )
            
            print("✅ 大语言模型响应成功:")
            collected_content = []
            # 循环接收流式输出的每一个文本碎片（chunk）
            for chunk in response:
                if not chunk.choices:
                    continue
                content = chunk.choices[0].delta.content or ""
                print(content, end="", flush=True)  # 实时打印到控制台
                collected_content.append(content)
            print()  # 流式结束后换行
            return "".join(collected_content)

        except Exception as e:
            print(f"❌ 调用LLM API时发生错误: {e}")
            return None

# --- 客户端单独测试代码 ---
if __name__ == '__main__':
    try:
        # 实例化时不需要传参，它会自动去读 .env
        llmClient = HelloAgentsLLM()
        
        exampleMessages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "你好，请问你是谁？"}
        ]
        
        print("--- 单独测试客户端连接 ---")
        responseText = llmClient.think(exampleMessages)

    except ValueError as e:
        print(e)