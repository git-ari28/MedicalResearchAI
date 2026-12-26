
import sys
import json
import asyncio

from pathlib import Path

from mcp import ClientSession, StdioServerParameters

from mcp.client.stdio import stdio_client


# Locate our MCP server file

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SERVER_PATH = PROJECT_ROOT / "mcp_server.py"


# Configure the MCP server process

server_params = StdioServerParameters(

    command=sys.executable,

    args=[str(SERVER_PATH)]

)


# Connect to MCP server

async def connect_to_server():

    async with stdio_client(server_params) as (
        read_stream,
        write_stream
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            # Initialize connection

            await session.initialize()

            print("Connected to MCP Server!")

            # Discover available tools

            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:

                print(
                    tool.name,
                    "-",
                    tool.description
                )

            return session


# Execute an MCP tool

async def execute_tool(tool_name, arguments):

    async with stdio_client(server_params) as (
        read_stream,
        write_stream
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            if result.isError:
                raise RuntimeError(
                    f"MCP tool failed: {result.content}"
                )

            # Our server returns JSON strings.

            for item in result.content:

                if hasattr(item, "text"):

                    return json.loads(item.text)

            raise ValueError(
                "MCP server returned no text result."
            )

# Wrapper for calling MCP tools from agents

async def call_mcp_tool(tool_name, arguments):

    return await execute_tool(
        tool_name,
        arguments
    )