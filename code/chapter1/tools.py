import os
import requests
from tavily import TavilyClient

def get_weather(city: str) -> str:
    """
    通过调用 wttr.in API 查询真实的实时天气信息。
    """
    # 使用 format=j1 获取 JSON 格式的返回
    url = f"https://wttr.in/{city}?format=j1"
    
    try:
        response = requests.get(url)
        response.raise_for_status() 
        data = response.json()
        
        # 提取当前天气状况和温度
        current_condition = data['current_condition'][0]
        weather_desc = current_condition['weatherDesc'][0]['value']
        temp_c = current_condition['temp_C']
        
        return f"{city}当前天气: {weather_desc}，气温 {temp_c} 摄氏度"
        
    except requests.exceptions.RequestException as e:
        return f"错误: 查询天气时遇到网络问题 - {e}"
    except (KeyError, IndexError):
        return f"错误: 解析天气数据失败，请检查城市名称是否正确。"


def get_attraction(city: str, weather: str) -> str:
    """
    根据城市和天气，使用 Tavily Search API 搜索并返回推荐的旅游景点。
    """
    # 从环境变量中读取 API 密钥
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "错误: 未配置 TAVILY_API_KEY 环境变量。"

    # 初始化 Tavily 客户端
    tavily = TavilyClient(api_key=api_key)
    
    # 构造精确的搜索 Query
    query = f"'{city}' 在 '{weather}' 天气下最值得去的旅游景点推荐及理由"
    
    try:
        # include_answer=True 会直接让 Tavily 返回一个大模型总结好的答案
        response = tavily.search(query=query, search_depth="basic", include_answer=True)
        
        if response.get("answer"):
            return response["answer"]
        
        # 降级备用方案：如果无总结，则拼接搜索列表
        formatted_results = []
        for result in response.get("results", []):
            formatted_results.append(f"- {result['title']}: {result['content']}")
        
        if not formatted_results:
             return "抱歉，没有找到相关的旅游景点推荐。"

        return "根据搜索，为您找到以下信息:\n" + "\n".join(formatted_results)

    except Exception as e:
        return f"错误: 执行 Tavily 搜索时出现问题 - {e}"

# 导出工具字典，方便主程序根据字符串动态调用
available_tools = {
    "get_weather": get_weather,
    "get_attraction": get_attraction,
}