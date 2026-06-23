# my_llm.py
import os
from typing import Optional
from openai import OpenAI
from hello_agents import HelloAgentsLLM

class MyLLM(HelloAgentsLLM):
    """
    一个自定义的LLM客户端,通过继承增加了对ModelScope的支持。
    """
    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        provider: Optional[str] = "auto",
        **kwargs
    ):
        # 检查provider是否为我们想处理的'modelscope'
        if provider == "modelscope":
            print("正在使用自定义的 ModelScope Provider")
            self.provider = "modelscope"
            
            # 解析 ModelScope 的凭证
            self.api_key = api_key or os.getenv("API_KEY")
            self.base_url = base_url or os.getenv("BASE_URL")
            
            # 验证凭证是否存在
            if not self.api_key:
                raise ValueError("ModelScope API key not found. Please set API_KEY environment variable.")
            
            # 设置默认模型和其他参数
            self.model = model or os.getenv("MODEL_ID") or "Qwen/Qwen2.5-VL-72B-Instruct"
            self.temperature = kwargs.get('temperature', 0.7)
            self.max_tokens = kwargs.get('max_tokens')
            self.timeout = kwargs.get('timeout', 60)
            
            # 使用获取的参数创建OpenAI客户端实例
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url, timeout=self.timeout)

            # ================= 🚨 扩展：清洗 ModelScope 的流数据 =================

            # 备份原始的 create 方法
            raw_create = self._client.chat.completions.create

            # 定义一个包装函数，用来过滤掉无效的 chunk
            def safe_create(*args, **wrapped_kwargs):
                response = raw_create(*args, **wrapped_kwargs)
                
                # 如果是流式传输，进行动态拦截清洗
                if wrapped_kwargs.get("stream", False) or any(args): 
                    def chunk_filter_generator():
                        for chunk in response:
                            # 过滤：如果 choices 为空，直接跳过，防止父类 think() 报 IndexError
                            if not hasattr(chunk, 'choices') or len(chunk.choices) == 0:
                                continue
                            yield chunk
                    return chunk_filter_generator()
                
                return response

            # 将包装后的方法重新赋值回去
            self._client.chat.completions.create = safe_create
            # =====================================================================

        else:
            # 如果不是 modelscope, 则完全使用父类的原始逻辑来处理
            super().__init__(model=model, api_key=api_key, base_url=base_url, provider=provider, **kwargs)