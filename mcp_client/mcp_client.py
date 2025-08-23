from typing import Optional
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from utils.logger import logger


class MCPClient:
    def __init__(self):
        self.session: Optional[ClientSession]
        self.exist_stack = AsyncExitStack()
        self.llm = ''
        self.tools = []
        self.messages = []
        self.logger = logger

    async def connectMCPServer(self, serverPath):
        try:
            server_params = StdioServerParameters(
                command='python', args=[serverPath], env=None)

            stdio_transport = await self.exist_stack.enter_async_context(stdio_client(server_params))

            self.stdio, self.write = stdio_transport

            self.session = await self.exist_stack.enter_async_context(ClientSession(self.stdio, self.write))

            await self.session.initialize()

            self.logger.info("Connected to MCP Server")

            mcpToolsList = await self.getListOfMCPTools()

            self.tools = [
                {'name': tool.name,
                 'description': tool.description,
                 'input_schema': tool.inputSchema}
                for tool in mcpToolsList]

            self.logger.info(f"Avaiable tools: {self.tools}")

        except Exception as e:
            pass

    def callMCPTool(self):
        pass

    async def getListOfMCPTools(self):
        try:
            toolsList = await self.session.list_tools()
            return toolsList.tools

        except Exception as e:
            self.logger.error(f"Error getting tools: {e}")

    def processQuery():
        pass

    def invokeLLM():
        pass

    def finishSession():
        pass
