from collections.abc import Awaitable, Callable

type TypeTools = dict[str, Callable[..., Awaitable[None]]]
