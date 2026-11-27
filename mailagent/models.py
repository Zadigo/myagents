import pydantic


class EmailBody(pydantic.BaseModel):
    size: int = pydantic.Field(...)
    data: str | None = pydantic.Field(None)


class EmailPayload(pydantic.BaseModel):
    partId: str = pydantic.Field(...)
    mimeType: str = pydantic.Field(...)
    filename: str = pydantic.Field(...)
    headers: list[dict[str, str]] = pydantic.Field(default_factory=list)
    body: EmailBody = pydantic.Field(...)
    parts: list[EmailPayload] = pydantic.Field(default_factory=list)


class Email(pydantic.BaseModel):
    id: str = pydantic.Field(...)
    threadId: str = pydantic.Field(...)
    labelIds: list[str] = pydantic.Field(default_factory=list)
    snippet: str = pydantic.Field(...)
    payload: EmailPayload = pydantic.Field(...)
    sizeEstimate: int = pydantic.Field(...)
    historyId: int = pydantic.Field(...)
    internalDate: str = pydantic.Field(...)
