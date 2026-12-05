from langchain_openai import ChatOpenAI

from app.runtime.context.models import RuntimeContext


class ChatModelFactory:

    def __init__(self, secret_resolver):
        self.secret_resolver = secret_resolver

    async def create(
        self,
        runtime_context: RuntimeContext,
    ) -> ChatOpenAI:

        model_config = runtime_context.model_config

        api_key = await self.secret_resolver.resolve(
            model_config.secret_ref
        )

        model = ChatOpenAI(
            model=model_config.model_name,
            api_key=api_key,
            temperature=model_config.temperature,
            timeout=model_config.timeout_seconds,
            max_retries=0,
        )

        return model