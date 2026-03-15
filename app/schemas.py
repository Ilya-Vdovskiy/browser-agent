from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class PageState(BaseModel):
    url: str
    title: str
    is_closed: bool


class InteractiveElement(BaseModel):
    ref: str
    tag: str
    role: str | None = None
    type: str | None = None
    text: str = ""
    aria_label: str | None = None
    placeholder: str | None = None
    href: str | None = None
    value: str | None = None
    enabled: bool = True
    visible: bool = True


class PageSnapshot(BaseModel):
    url: str
    title: str
    visible_text: str = Field(default="", description="Truncated visible page text")
    elements: list[InteractiveElement] = Field(default_factory=list)


class ToolResult(BaseModel):
    ok: bool
    message: str
    data: dict | None = None


ActionType = Literal[
    "search_web",
    "open_url",
    "get_page_snapshot",
    "click",
    "type",
    "press_key",
    "scroll",
    "wait",
    "back",
    "ask_user",
    "done",
]


class AgentAction(BaseModel):
    action: ActionType
    args: dict = Field(default_factory=dict)
    reasoning: str = ""