from typing import Optional
from contextlib import AsyncExitStack
from mcp import ClientSession


class MCPClient:
    def __init__(self):
        self.session: Optional[ClientSession]
        self.exist_stack = AsyncExitStack()
        self.llm = ''
        self.tools = []
        self.messages = []

    def connectMCPServer():
        pass

    def callMCPTools():
        pass

    def processQuery():
        pass

    def invokeLLM():
        pass

    def finishSession():
        pass
