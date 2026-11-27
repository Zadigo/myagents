from baseagent.tools import ToolManager


async def test_tool_manager():
    manager = ToolManager()

    @manager.register
    async def simple_func():
        return True

    assert manager.get("simple_func") is not None
    assert await manager.get("simple_func")() is True
    assert await manager.call("simple_func", {})
