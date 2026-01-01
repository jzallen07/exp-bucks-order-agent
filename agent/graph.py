"""LangGraph workflow for the Starbucks barista agent."""

import os
from typing import Annotated, Literal

from dotenv import load_dotenv
from langchain_core.messages import AnyMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from typing_extensions import TypedDict

from .prompts import get_system_prompt

load_dotenv()


class AgentState(TypedDict):
    """State for the barista agent graph."""
    messages: Annotated[list[AnyMessage], add_messages]
    thread_id: str


def build_graph(tools: list) -> StateGraph:
    """
    Build the LangGraph workflow for the barista agent.
    
    Args:
        tools: List of tools available to the agent
        
    Returns:
        A compiled StateGraph ready to be used with a checkpointer
    """
    # Initialize the LLM with tool binding
    llm = ChatOpenAI(
        model="gpt-5-nano-2025-08-07",
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.7,
        streaming=True,
    )
    llm_with_tools = llm.bind_tools(tools)
    
    # Get the system prompt
    system_prompt = get_system_prompt()
    
    async def agent_node(state: AgentState) -> dict:
        """
        The agent node that processes messages and generates responses.
        
        This node:
        1. Adds the system prompt if not present
        2. Invokes the LLM with the conversation history
        3. Returns the response to be added to messages
        """
        messages = state["messages"]
        
        # Ensure system message is first
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=system_prompt)] + list(messages)
        
        # Invoke the LLM
        response = await llm_with_tools.ainvoke(messages)
        
        return {"messages": [response]}
    
    def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
        """
        Determine whether to continue to tools or end the conversation turn.
        
        If the last message has tool calls, route to the tools node.
        Otherwise, end the turn and return the response to the user.
        """
        last_message = state["messages"][-1]
        
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        
        return END
    
    # Create the tools node
    tools_node = ToolNode(tools)
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tools_node)
    
    # Add edges
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue)
    graph.add_edge("tools", "agent")
    
    return graph

