import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
from contextlib import asynccontextmanager
from mcp_client.mcp import MCPClient
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pathlib import Path

load_dotenv()


class Settings(BaseSettings):
    # Dynamic path to MCP server
    server_script_path: str = str(Path.cwd() / "mcp-server" / "main.py")


settings = Settings()
client = MCPClient()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Connect using your existing method
        await client.connectMCPServer(settings.server_script_path)
        app.state.client = client
        yield
    except Exception as e:
        print(f"Error during lifespan: {e}")
        raise HTTPException(
            status_code=500, detail="Error during MCP client startup") from e
    finally:
        # Cleanup / disconnect
        try:
            await client.cleanup()
        except Exception as cleanup_error:
            print(f"Error during MCP client cleanup: {cleanup_error}")


app = FastAPI(title="MCP Client API", lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TaskRequest(BaseModel):
    prompt: str
    parameters: Dict[str, Any] = {}


class TaskResponse(BaseModel):
    response: Any


@app.post("/ai-task", response_model=TaskResponse)
async def ai_task(task: TaskRequest):
    """
    Send prompt + parameters to MCP client.
    MCP only accepts a string, so we encode parameters as JSON inside the query.
    """
    try:
        # Combine prompt and parameters into one string
        full_query = task.prompt
        if task.parameters:
            params_str = json.dumps(task.parameters)
            full_query += f"\nParameters: {params_str}"

        response = await client.processQuery(full_query)
        return TaskResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
