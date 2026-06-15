from openai import OpenAI

class OpenAICompatibleClient:
    """
    一个通用的客户端，用于调用任何兼容 OpenAI 接口规范的 LLM 服务。
    """
    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        # 初始化 OpenAI 官方 SDK 客户端，但通过 base_url 转向不同的服务商
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, prompt: str, system_prompt: str) -> str:
        """
        调用 LLM API 来生成回应。
        """
        print("🤖 [🧠 大模型] 收到请求，正在思考中...")
        try:
            # 组装对话历史
            messages = [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': prompt}
            ]
            
            # 发起非流式请求
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=False
            )
            
            answer = response.choices[0].message.content
            print("🤖 [🧠 大模型] 思考完毕，成功响应。")
            return answer
            
        except Exception as e:
            print(f"❌ 调用 LLM API 时发生错误: {e}")
            return "错误:调用语言模型服务时出错。"