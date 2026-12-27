from fastapi import HTTPException
from anthropic.types.content_block import ContentBlock
from voyageai.object.reranking import RerankingResult
from config import config

from anthropic import Anthropic
from anthropic.types import MessageParam, Message

import json

from schemas.types import ModelSource
from schemas.output import ModelResponse

class ModelService:
    client = None
    messages: list[MessageParam] | None = None 

    def __init__(self):
        self.messages = []
        self.client = Anthropic(
            # base_url="http://localhost:12434/engines",
            api_key=config.anthropic_api_key.get_secret_value()  # qualsiasi stringa va bene
        )

    def query(self, query: str, docs: list[RerankingResult]) -> ModelResponse:
        if query is not None and docs is not None:
            topDocuments = '\n'.join([
                json.loads(doc.document)["text"]
                for doc in docs
            ])

            sources: list[ModelSource] = [
                ModelSource(
                    json.loads(doc.document)["source"],
                    json.loads(doc.document)["page"]
                )
                for doc in docs
            ]

            prompt = f"""\
                You have been tasked with helping us to answer the following query:
                <query>
                {query}
                </query>
                You have access to the following documents which are meant to provide context as you answer the query:
                <documents>
                {topDocuments}
                </documents>
                Please remain faithful to the underlying context, never deviate from it. If you do not know the answer, please just tell us.
                Answer the question now, and avoid providing preamble such as 'Here is the answer', etc. \
                You must not mentioned the document in the output. Just use it to build a good response. \
            """

            userMessage: MessageParam = {
                "role": 'user',
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
            self.messages.append(userMessage)

            response: Message = self.client.messages.create(
                max_tokens=4096,
                model=config.anthropic_model or 'claude-haiku-4-5',
                messages=[ *self.messages ],
                cache_control={ "type": 'ephemeral', "ttl": '1h' }
            )

            resp: str = ""
            responseContent: list[ContentBlock] = []
            for block in response.content:
                if block.type == 'text':
                    responseContent.append(
                        {
                            "type": block.type,
                            "text": block.text
                        }
                    )
                    resp = resp.join(block.text)


            modelMessage: MessageParam = {
                "role": "assistant",
                "content": responseContent
            } 
            self.messages.append(modelMessage)

            return ModelResponse(resp, sources)

        else:
            raise HTTPException(status_code=404, detail="Query or documents are not specified")
