import os
from typing import Optional
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp_client.logger import logger
from groq import Groq
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

# Initialize Groq client
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")


class MCPClient:
    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.exist_stack = AsyncExitStack()
        self.tools = []
        self.llm = Groq(api_key=GROQ_API_KEY)

        self.messages = []
        self.logger = logger

    async def connectMCPServer(self, serverPath: str):
        try:
            server_params = StdioServerParameters(
                command='python', args=[serverPath], env=None
            )

            stdio_transport = await self.exist_stack.enter_async_context(
                stdio_client(server_params)
            )

            self.stdio, self.write = stdio_transport

            self.session = await self.exist_stack.enter_async_context(
                ClientSession(self.stdio, self.write)
            )

            await self.session.initialize()
            self.logger.info("Connected to MCP Server")

            mcpToolsList = await self.getListOfMCPTools()
            self.tools = [
                {'name': tool.name,
                 'description': tool.description,
                 'input_schema': tool.inputSchema}
                for tool in mcpToolsList
            ]
            self.logger.info(f"Available tools: {self.tools}")

        except Exception as e:
            self.logger.error(f"Error connecting to MCP server: {e}")
            raise

    async def getListOfMCPTools(self):
        try:
            toolsList = await self.session.list_tools()
            return toolsList.tools
        except Exception as e:
            self.logger.error(f"Error getting tools: {e}")
            return []

    async def processQuery(self, query: str):
        try:
            self.logger.info(f"Processing query: {query}")
            self.messages = [{"role": "user", "content": query}]

            while True:
                response = self.invokeLLM()  # Synchronous call

                # If response contains only text, finish
                if len(response.content) == 1 and response.content[0]["type"] == 'text':
                    assistant_message = {
                        "role": "assistant",
                        "content": response.content[0]["text"]
                    }
                    self.messages.append(assistant_message)
                    break

                # Handle mixed responses (text + tool calls)
                for content in response.content:
                    if content["type"] == 'text':
                        self.messages.append({
                            "role": "assistant",
                            "content": content["text"]
                        })
                    elif content["type"] == 'tool_call':
                        tool_name = content["name"]
                        tool_args = content["input"]
                        tool_use_id = content["id"]
                        self.logger.info(
                            f"Calling tool {tool_name} with args {tool_args}")
                        try:
                            result = await self.session.call_tool(tool_name, tool_args)
                            self.logger.info(
                                f"Tool {tool_name} result: {str(result)[:100]}...")
                            self.messages.append({
                                "role": "user",
                                "content": [{
                                    "type": "tool_result",
                                    "tool_use_id": tool_use_id,
                                    "content": result.content
                                }]
                            })
                        except Exception as e:
                            self.logger.error(
                                f"Error calling tool {tool_name}: {e}")
                            raise
            return self.messages

        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            raise

    def invokeLLM(self):
        """Synchronous Groq LLM call"""
        try:
            self.logger.info('Calling Groq LLM')

            response = self.llm.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": m["role"], "content": m["content"]}
                          for m in self.messages],
                max_tokens=1000
            )

            # Wrap Groq response in same structure as Anthropic version
            return type("Response", (), {
                "content": [{"type": "text", "text": response.choices[0].message.content}]
            })()

        except Exception as e:
            self.logger.error(f"Error invoking LLM: {e}")
            raise

    async def cleanup(self):
        if self.session:
            await self.session.close()
        await self.exist_stack.aclose()
        self.logger.info("Session finished")
