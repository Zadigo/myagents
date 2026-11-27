import aiofiles

from baseagent.main import check_questions
from baseagent.models import Question
from baseagent.skills import load_skills


async def test_load_skills():
    async for skill in load_skills():
        assert skill is not None
        assert skill.description != ""


async def test_check_questions():
    questions = await check_questions()
    assert isinstance(questions, list)
    for item in questions:
        assert not item.completed


async def test_update_file(tmp_path):
    questions = [Question(question="What is AI?", expected="No", completed=False)]

    async with aiofiles.open(tmp_path / "questions.json", "w") as f:
        await f.write(str(questions))
