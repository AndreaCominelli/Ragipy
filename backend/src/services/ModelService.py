from collections.abc import AsyncIterable

from fastapi import HTTPException
from fastapi.sse import ServerSentEvent

from config import config

from anthropic import AsyncAnthropic
from anthropic.types import MessageParam

from schemas.types import ModelSource, ModelStatus
from schemas.output import ModelResponse

from dataclasses import asdict

import json

import base64

from pathlib import Path

def sendModelStatus(status: ModelStatus) -> ServerSentEvent:
    return ServerSentEvent(data={"message": status.value}, event="status")

class ModelService:
    client = None
    messages: list[MessageParam] | None = None 
    containerId: str | None = None

    def __init__(self):
        self.messages = []
        self.client = AsyncAnthropic(
            # base_url="http://localhost:12434/engines",
            api_key=config.anthropic_api_key.get_secret_value()  # qualsiasi stringa va bene
        )

    async def query(self, prompt: str, sources: list[ModelSource], images: list[Path]) -> AsyncIterable[ServerSentEvent]:
        if prompt is not None:

            userImageContent = [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": base64.standard_b64encode(image.read_bytes()).decode("utf-8")
                    }
                }
                for image in images
            ]
            

            userMessage: MessageParam = {
                "role": 'user',
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    *userImageContent
                ]
            }
            self.messages.append(userMessage)

            async with self.client.messages.stream(
                container=self.containerId,
                max_tokens=8192,
                model=config.anthropic_model or 'claude-haiku-5-5',
                messages=[ *self.messages ],
                cache_control={ "type": 'ephemeral', "ttl": '5m' },
                tools=[{"type": "web_search_20260209", "name":"web_search"}],
            ) as stream:
                async for event in stream:
                    if event.type == "content_block_stop" and event.content_block.type == "web_search_tool_result":
                        yield sendModelStatus(ModelStatus.SEARCHING_WEB)
                    elif len(sources) > 0:
                        yield sendModelStatus(ModelStatus.READING_DOCS)

                finale = await stream.get_final_message()
        
            resp = "".join(b.text for b in finale.content if b.type == "text")
            self.messages = [*self.messages, {"role": "assistant", "content": resp}]

            modelResponse = ModelResponse(resp, sources)
            yield ServerSentEvent(raw_data=json.dumps(asdict(modelResponse)), event="done")

        else:
            raise HTTPException(status_code=404, detail="Query or documents are not specified")
