import asyncio
from contextvars import ContextVar
from typing import AsyncIterator, Optional

_current_emitter: ContextVar[Optional["EventEmitter"]] = ContextVar(
    "_current_emitter", default=None
)


def get_emitter() -> Optional["EventEmitter"]:
    return _current_emitter.get()


def set_emitter(emitter: Optional["EventEmitter"]):
    _current_emitter.set(emitter)


class EventEmitter:
    def __init__(self):
        self._queue: asyncio.Queue[Optional[dict]] = asyncio.Queue()

    async def emit(self, message: str, event: str = "status"):
        await self._queue.put({"event": event, "message": message})

    async def close(self):
        await self._queue.put(None)

    async def __aiter__(self) -> AsyncIterator[dict]:
        while True:
            item = await self._queue.get()
            if item is None:
                break
            yield item
