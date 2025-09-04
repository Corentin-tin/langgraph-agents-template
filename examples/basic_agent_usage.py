"""
Basic Agent Usage Example

This example demonstrates how to use the agent templates programmatically
without the Chainlit interface.
"""

import asyncio
import os
from typing import Dict, Any

# Import agent graphs
from src.agents.general.react_agent.graph import graph as react_graph
from src.agents.general.memory_agent.graph import graph as memory_graph
from src.agents.general.new_simple_agent.graph import graph as simple_graph

async def test_simple_agent():
    """Test the simple agent with a basic message."""
    print("Testing Simple Agent...")
    
    # Create initial state
    initial_state = {
        "messages": [{"role": "user", "content": "Hello! How are you?"}]
    }
    
    try:
        # Run the agent
        result = await simple_graph.ainvoke(initial_state)
        print(f"Simple Agent Response: {result}")
    except Exception as e:
        print(f"Error testing simple agent: {e}")
    
    print("-" * 50)

async def test_react_agent():
    """Test the react agent with a tool-requiring task."""
    print("Testing React Agent...")
    
    # Create initial state
    initial_state = {
        "messages": [{"role": "user", "content": "What's the weather like today?"}]
    }
    
    try:
        # Run the agent
        result = await react_graph.ainvoke(initial_state)
        print(f"React Agent Response: {result}")
    except Exception as e:
        print(f"Error testing react agent: {e}")
    
    print("-" * 50)

async def test_memory_agent():
    """Test the memory agent with context."""
    print("Testing Memory Agent...")
    
    # Create initial state
    initial_state = {
        "messages": [{"role": "user", "content": "My name is John and I like hiking."}],
        "memory": {}
    }
    
    try:
        # Run the agent
        result = await memory_graph.ainvoke(initial_state)
        print(f"Memory Agent Response: {result}")
        
        # Test with follow-up that requires memory
        follow_up_state = {
            "messages": [{"role": "user", "content": "What do you remember about me?"}],
            "memory": result.get("memory", {})
        }
        
        follow_up_result = await memory_graph.ainvoke(follow_up_state)
        print(f"Memory Agent Follow-up: {follow_up_result}")
        
    except Exception as e:
        print(f"Error testing memory agent: {e}")
    
    print("-" * 50)

async def main():
    """Run all agent tests."""
    print("LangGraph Agents Template - Basic Usage Example")
    print("=" * 50)
    
    # Check environment variables
    required_vars = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"Warning: Missing environment variables: {missing_vars}")
        print("Some agents may not work without proper API keys.")
        print("Please set up your .env file based on .env.template")
        print("-" * 50)
    
    # Test each agent
    await test_simple_agent()
    await test_react_agent()
    await test_memory_agent()
    
    print("Example completed!")

if __name__ == "__main__":
    # Run the example
    asyncio.run(main())
