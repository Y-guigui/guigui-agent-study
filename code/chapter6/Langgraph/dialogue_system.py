import os
from typing import TypedDict, Annotated
from dotenv import load_dotenv

# 引入 LangChain & LangGraph 相关组件
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from tavily import TavilyClient
from serpapi import GoogleSearch

# 1. 初始化与配置加载
load_dotenv()

# 使用你 .env 文件中配置的魔搭大模型和 Tavily 密钥
llm = ChatOpenAI(
    model=os.getenv("MODEL_ID"),
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
    temperature=0.7
)
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# 2. 定义全局状态（公共账本）
class SearchState(TypedDict):
    messages: Annotated[list, add_messages]  # 滚动保存对话历史
    user_query: str      # 经过LLM理解后的用户需求总结
    search_query: str    # 优化后用于 Google 搜索的关键词
    search_results: str  # SerpApi 搜索返回的结果
    final_answer: str    # 最终生成的答案
    step: str            # 标记当前步骤状态（如 understood, searched, search_failed）


# 3. 定义工作流节点函数

def understand_query_node(state: SearchState) -> dict:
    """【步骤1】理解用户查询并生成最精准的搜索关键词"""
    user_message = state["messages"][-1].content
    
    understand_prompt = f"""分析用户的查询："{user_message}"
请完成两个任务：
1. 简洁总结用户想要了解什么
2. 生成最适合搜索引擎的关键词（中英文均可，要精准）

格式：
理解：[用户需求总结]
搜索词：[最佳搜索关键词]"""

    response = llm.invoke([SystemMessage(content=understand_prompt)])
    response_text = response.content
    
    # 解析 LLM 的输出，提取搜索关键词
    search_query = user_message  # 默认兜底使用原始查询
    if "搜索词：" in response_text:
        search_query = response_text.split("搜索词：")[1].strip()
    
    # 返回更新的字典，会自动合并到全局 SearchState 中
    return {
        "user_query": response_text,
        "search_query": search_query,
        "step": "understood",
        "messages": [AIMessage(content=f"🤖 规划阶段：为您优化的搜索词为【{search_query}】")]
    }


def serpapi_search_node(state: SearchState) -> dict:
    """【步骤2】使用 SerpApi 进行真实的 Google 搜索"""
    search_query = state["search_query"]
    api_key = os.getenv("SERPAPI_API_KEY")
    
    try:
        print(f"🔍 [执行阶段] 正在通过 SerpApi 检索 Google: {search_query}")
        
        # 配置 SerpApi 搜索参数
        params = {
            "q": search_query,
            "hl": "zh-cn",  # 语言设为中文
            "gl": "cn",     # 地理位置
            "api_key": api_key
        }
        
        search = GoogleSearch(params)
        results = search.get_dict()
        
        # 解析 Google 搜索特有的有机结果 (Organic Results)
        organic_results = results.get("organic_results", [])
        
        # 拼接前 4 条搜索结果的标题和摘要
        search_snippets = []
        for r in organic_results[:4]:
            search_snippets.append(f"- {r.get('title')}: {r.get('snippet')}")
            
        search_results = "\n".join(search_snippets)
        
        if not search_results:
            search_results = "未找到相关的 Google 网页结果。"
        
        return {
            "search_results": search_results,
            "step": "searched",
            "messages": [AIMessage(content="✅ Google 实时数据抓取完成。")]
        }
    except Exception as e:
        print(f"❌ SerpApi 节点发生异常: {e}")
        return {
            "search_results": f"搜索失败：{e}",
            "step": "search_failed",
            "messages": [AIMessage(content="⚠️ 联网搜索失败，启动本地知识库回答。")]
        }


def generate_answer_node(state: SearchState) -> dict:
    """【步骤3】基于状态机当前的数据状态，智能选择生成策略"""
    if state["step"] == "search_failed":
        fallback_prompt = f"网络搜索API暂时不可用，请基于您的知识回答用户的问题：\n用户问题：{state['user_query']}"
        response = llm.invoke([SystemMessage(content=fallback_prompt)])
    else:
        answer_prompt = f"""基于以下最新的 Google 搜索结果，为用户提供完整、准确、有条理的回答：
用户问题：{state['user_query']}
最新搜索结果参考：
{state['search_results']}
"""
        response = llm.invoke([SystemMessage(content=answer_prompt)])
    
    return {
        "final_answer": response.content,
        "step": "completed",
        "messages": [AIMessage(content=response.content)]
    }


# 4. 组装有向图并编译

def create_search_assistant():
    workflow = StateGraph(SearchState)
    
    # 添加节点
    workflow.add_node("understand", understand_query_node)
    workflow.add_node("search", serpapi_search_node)  # 使用 SerpApi 节点
    workflow.add_node("answer", generate_answer_node)
    
    # 线性流向编排
    workflow.add_edge(START, "understand")     
    workflow.add_edge("understand", "search")  
    workflow.add_edge("search", "answer")      
    workflow.add_edge("answer", END)           
    
    memory = InMemorySaver()
    app = workflow.compile(checkpointer=memory)
    return app


# 5. 触发测试运行
if __name__ == "__main__":
    assistant = create_search_assistant()
    
    # 模拟用户提问
    initial_inputs = {
        "messages": [HumanMessage(content="帮我查查北京时间2026年6月23号银川市的天气情况？")]
    }
    
    print("🚀 问答助手流水线（SerpApi版）正式启动...\n")
    
    config = {"configurable": {"thread_id": "test_channel_002"}}
    for event in assistant.stream(initial_inputs, config=config):
        for node_name, node_output in event.items():
            print(f"\n📢 [ 节点运行完毕: {node_name} ]")
            if "messages" in node_output and node_output["messages"]:
                print(node_output["messages"][-1].content)