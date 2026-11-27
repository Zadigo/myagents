import pydantic


class Question(pydantic.BaseModel):
    question: str = pydantic.Field(...)
    expected: str = pydantic.Field(...)
    completed: bool = pydantic.Field(False)
