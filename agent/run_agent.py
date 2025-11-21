import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv

from agents import (
    Agent,
    Runner,
    set_default_openai_key,
    set_default_openai_api,
)
from agents.mcp import MCPServerStdio


async def main() -> None:
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in .env")

    set_default_openai_key(api_key)
    set_default_openai_api("chat_completions")

    repo_root = Path(__file__).resolve().parent.parent

    async with MCPServerStdio(
        name="support-assistant",
        params={
            "command": "python",
            "args": ["server.py"],
            "cwd": str(repo_root),
        },
    ) as mcp:
        agent = Agent(
            name="SupportAssistant",
            instructions=(
                "You are a support assistant.\n"
                "You have access to MCP tools from the 'support-assistant' server.\n"
                "Use the 'read_file' tool to read files from the workspace directory when needed.\n"
                "If asked about example.txt, call read_file('example.txt').\n"
                "Explain things simply and summarize in Danish when asked."
            ),
            model="gpt-4o-mini",
            mcp_servers=[mcp],
        )

        # 👇 HER ER DEN VIGTIGE ÆNDRING
        result = await Runner.run(
            agent,
            "Læs filen 'example.txt' fra workspace-mappen og skriv præcis, "
            "hvad der står i den. Lav derefter en kort opsummering på dansk.",
        )

        print("\n===== RESULT =====\n")
        print(result.final_output)  # 👈 se næste punkt
        print("\n===================\n")


if __name__ == "__main__":
    asyncio.run(main())