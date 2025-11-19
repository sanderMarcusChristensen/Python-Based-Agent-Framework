import asyncio
import os
from pathlib import Path

from agents import Agent, Runner
from agents.mcp import MCPServerStdio


async def main() -> None:
    """
    Minimal OpenAI AgentKit + MCP integration.

    WHAT THIS DOES:
    - Starts your MCP server (python server.py) via stdio.
    - Creates an Agent that can use the MCP tools.
    - Asks the agent to read example.txt and report what it says.
    """

    # 1) Make sure we have an API key
    if "OPENAI_API_KEY" not in os.environ:
        raise RuntimeError(
            "OPENAI_API_KEY is not set in the environment. "
            "Set it before running this script."
        )

    # 2) Figure out the repo root (where server.py lives)
    repo_root = Path(__file__).resolve().parent.parent

    # 3) Connect to your MCP server via stdio
    #    This is the same as doing: python server.py  (from repo root)
    async with MCPServerStdio(
        name="support-assistant",
        params={
            "command": "python",
            "args": ["server.py"],
            "cwd": str(repo_root),
        },
    ) as support_mcp:
        # 4) Define an agent that can use this MCP server's tools
        agent = Agent(
            name="SupportAssistant",
            instructions=(
                "You are a support assistant. "
                "You have access to MCP tools from the 'support-assistant' server. "
                "Use read_file to read files from the workspace directory when needed. "
                "If asked about example.txt, call read_file('example.txt'). "
                "Explain things simply."
            ),
            mcp_servers=[support_mcp],
        )

        # 5) Create a Runner to execute the agent
        runner = Runner(agents=[agent])

        # 6) Run ONE test prompt
        result = await runner.run(
            agent=agent,
            prompt=(
                "Read the file 'example.txt' from the workspace and tell me exactly "
                "what it says, then summarize it in Danish."
            ),
        )

        print("\n================ AGENT FINAL ANSWER ================\n")
        print(result.output_text)
        print("\n====================================================\n")


if __name__ == "__main__":
    # Run the async main() function
    asyncio.run(main())