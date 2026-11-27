import pathlib

import pydantic
import yaml

from baseagent.utils import SKILLS_DIR


class Skill(pydantic.BaseModel):
    path: pathlib.Path = pydantic.Field(...)
    text: str = pydantic.Field(...)
    description: str = pydantic.Field(...)


async def load_skills():
    for item in SKILLS_DIR:
        for path in item.glob("**/*.md"):
            if path.is_file() and path.exists():
                text = path.read_text(encoding="utf-8")

                tokens = text.split("---", 2)
                values = list(filter(lambda x: x != "" and x != "\n", tokens))

                yaml_data = yaml.safe_load(values[0])
                description = " ".join(yaml_data.get("description", "").split())

                yield Skill(path=path, text=text, description=description)
