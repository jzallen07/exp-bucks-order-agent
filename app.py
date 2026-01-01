"""
Starbucks Barista AI Agent - Chainlit Application

This is the main entry point for the Chainlit-based chat interface.
Run with: uv run chainlit run app.py
"""

import chainlit as cl
from langchain_core.messages import HumanMessage

from agent.checkpointer import cleanup_pool, get_checkpointer
from agent.graph import build_graph
from agent.tools import create_order
from db.session import engine
from models.order import Base


@cl.on_chat_start
async def on_chat_start():
    """
    Initialize the chat session.
    
    This runs when a new user connects and:
    1. Creates the database tables if they don't exist
    2. Builds the LangGraph workflow
    3. Compiles the graph with the PostgreSQL checkpointer
    4. Stores the compiled app in the user session
    """
    # Ensure database tables exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Build the agent graph with tools
    tools = [create_order]
    graph = build_graph(tools)
    
    # Get the checkpointer for state persistence
    checkpointer = await get_checkpointer()
    
    # Compile the graph with the checkpointer
    app = graph.compile(checkpointer=checkpointer)
    
    # Store in user session
    cl.user_session.set("app", app)
    cl.user_session.set("thread_id", cl.user_session.get("id"))
    
    # Send welcome message
    await cl.Message(
        content="☕ Welcome to Starbucks! I'm your virtual barista. What can I get started for you today?"
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """
    Handle incoming user messages.
    
    This processes each user message through the LangGraph workflow:
    1. Retrieves the compiled app from the session
    2. Invokes the graph with the user's message
    3. Uses the thread_id for conversation persistence
    4. Sends the agent's response back to the user
    """
    app = cl.user_session.get("app")
    thread_id = cl.user_session.get("thread_id")
    
    if not app or not thread_id:
        await cl.Message(
            content="Sorry, there was an error with your session. Please refresh the page."
        ).send()
        return
    
    # Configure the graph invocation with thread_id for persistence
    config = {"configurable": {"thread_id": thread_id}}
    
    # Create a message for streaming
    msg = cl.Message(content="")
    await msg.send()
    
    try:
        # Stream the graph response token by token
        async for event in app.astream_events(
            {
                "messages": [HumanMessage(content=message.content)],
                "thread_id": thread_id,
            },
            config=config,
            version="v2",
        ):
            # Stream LLM tokens as they arrive
            if event["event"] == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                if hasattr(chunk, "content") and chunk.content:
                    await msg.stream_token(chunk.content)
        
        # Finalize the message after streaming completes
        await msg.update()
        
    except Exception as e:
        msg.content = f"I apologize, but I encountered an error: {str(e)}. Please try again."
        await msg.update()


@cl.on_chat_end
async def on_chat_end():
    """Clean up resources when the chat session ends."""
    # Note: We don't close the pool here as it's shared across sessions
    # The pool will be cleaned up when the application shuts down
    pass


@cl.on_stop
async def on_stop():
    """Handle when the user stops a running response."""
    pass

