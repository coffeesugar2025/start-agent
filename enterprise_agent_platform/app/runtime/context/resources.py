from contextlib import AsyncExitStack
from typing import Any


class RuntimeResources:

    def __init__(self) -> None:
        self._stack = AsyncExitStack()
        self._resources: dict[str, Any] = {}
        self._closed = False

    async def __aenter__(self):
        await self._stack.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type,
        exc_val,
        exc_tb,
    ):
        await self.aclose()

    def register(
        self,
        name: str,
        resource: Any,
    ) -> None:
        if self._closed:
            raise RuntimeError(
                "RuntimeResources already closed"
            )

        if name in self._resources:
            raise ValueError(
                f"Resource already registered: {name}"
            )

        self._resources[name] = resource

    def get(self, name: str) -> Any:
        if self._closed:
            raise RuntimeError(
                "RuntimeResources already closed"
            )

        try:
            return self._resources[name]
        except KeyError:
            raise KeyError(
                f"Runtime resource not found: {name}"
            )

    async def enter_async_context(self, resource):
        return await self._stack.enter_async_context(
            resource
        )

    def push_async_callback(self, callback, *args):
        self._stack.push_async_callback(
            callback,
            *args,
        )

    async def aclose(self):
        if self._closed:
            return

        self._closed = True

        try:
            await self._stack.aclose()
        finally:
            self._resources.clear()