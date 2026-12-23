import json
import os
import httpx

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "llama3.2"
)


async def generate_pipeline(description: str):
    prompt = f"""
    You are a workflow automation architect.

    Convert the following user requirement into a DAG pipeline.

    Requirement:
    {description}

    Return ONLY JSON in this format:
    {{
      "name": "Pipeline name",
      "description": "Description",
      "tasks": [
        {{
          "name": "fetch_data",
          "task_type": "demo",
          "config": {{"delay": 2}},
          "dependencies": []
        }}
      ]
    }}

    Rules:
    - Task names must be unique.
    - Dependencies must reference existing task names.
    - Do not create circular dependencies.
    - Use simple task names without spaces.
    """

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }
            )

            response.raise_for_status()

            result = response.json()
            pipeline = json.loads(result["response"])

            return pipeline

    except Exception as exc:
        raise RuntimeError(
            f"AI pipeline generation failed: {str(exc)}"
        )
