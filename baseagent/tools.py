from collections.abc import Awaitable, Callable
from functools import wraps
from typing import ClassVar

TOOLS: dict[str, Callable[..., Awaitable[None]]] = {}


class ToolManager[T = Callable[..., Awaitable[None]]]:
    TOOLS: ClassVar[dict[str, T]] = {}

    def register(self, func: T) -> None:
        self.TOOLS[func.__name__] = func

        @wraps(func)
        async def wrapper(kwargs: dict):
            return await func(**kwargs)

        return wrapper

    def get(self, name: str) -> T | None:
        return self.TOOLS.get(name)

    async def call(self, name: str, kwargs: dict):
        func = self.get(name)
        if func is not None:
            return await func(**kwargs)
        return None


tool_manager = ToolManager()
