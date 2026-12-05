from contextlib import AsyncExitStack


class RuntimeResources:

    def __init__(self):
        self._stack = AsyncExitStack()
        self._entered = False
        self._closed = False

    async def __aenter__(self):
        if self._entered:
            raise RuntimeError(
                "RuntimeResources already entered"
            )

        if self._closed:
            raise RuntimeError(
                "RuntimeResources already closed"
            )

        await self._stack.__aenter__()
        self._entered = True

        return self

    async def enter_async_context(self, resource):
        if not self._entered or self._closed:
            raise RuntimeError(
                "RuntimeResources is not active"
            )

        return await self._stack.enter_async_context(
            resource
        )

    def push_async_callback(self, callback, *args, **kwargs):
        if not self._entered or self._closed:
            raise RuntimeError(
                "RuntimeResources is not active"
            )

        self._stack.push_async_callback(
            callback,
            *args,
            **kwargs,
        )

    async def aclose(self):
        if self._closed:
            return

        self._closed = True

        if self._entered:
            await self._stack.aclose()

    async def __aexit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):
        if self._closed:
            return False

        self._closed = True

        if self._entered:
            return await self._stack.__aexit__(
                exc_type,
                exc_value,
                traceback,
            )

        return False