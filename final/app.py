import asyncio
import os
import sys
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

BASE = Path(__file__).resolve().parent

async def main():
    skill = (BASE / "skills/soc-analysis/SKILL.md").read_text()

    client = MultiServerMCPClient({
        "soc": {
            "command": sys.executable,
            "args": [str(BASE / "soc_server.py")],
            "transport": "stdio"
        }
    })

    tools = await client.get_tools()

    model = ChatGoogleGenerativeAI(
        model=os.getenv("GOOGLE_MODEL", "gemini-3.1-flash-lite"),
        temperature=0
    )

    agent = create_react_agent(
        model,
        tools,
        prompt=skill
    )

    print("=" * 55)
    print("AI SOC Security Operations Agent")
    print("FAU Email: zreviere2022@fau.edu")
    print("Available tools:", len(tools))
    print("=" * 55)

    while True:
        prompt = input("\nSOC Analyst > ").strip()

        if prompt.lower() in ("exit", "quit"):
            break

        if not prompt:
            continue

        result = await agent.ainvoke({
            "messages": [("user", prompt)]
        })

        for message in result["messages"]:
            if getattr(message, "tool_calls", None):
                for call in message.tool_calls:
                    print("\nMCP Tool:", call["name"])

        print("\nAI SOC Agent:")
        content = result["messages"][-1].content
        if isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    print(block.get("text", ""))
        else:
            print(content)

if __name__ == "__main__":
    asyncio.run(main())
