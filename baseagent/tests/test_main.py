from main import run_model
from simplecron.context import Context


async def test_run_model():
    context = Context()
    await run_model(context)
