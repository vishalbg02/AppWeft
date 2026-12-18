"""Document MCP results while preserving the existing CLI and dashboard JSON."""

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, RootModel

from .bridge import Preset


class JobSummary(BaseModel):
    """Compact queue entry. Pass id to status and thread to follow-up requests."""

    id: Annotated[
        str, Field(description="Job identifier for status, control and output tools.")
    ]
    thread: Annotated[
        str, Field(description="Shared conversation identifier for follow-up requests.")
    ]
    state: Annotated[
        str,
        Field(
            description="Current queue state. Inspect status for results and errors."
        ),
    ]
    title: Annotated[
        str, Field(description="First 120 characters of the first request.")
    ]
    updated: Annotated[float, Field(description="Last update in Unix seconds.")]
    completed: Annotated[int, Field(description="Number of completed steps.")]
    count: Annotated[int, Field(description="Total number of ordered steps.")]
    error: Annotated[
        str, Field(description="Job error if present, otherwise an empty string.")
    ]
    targets: Annotated[
        list[str], Field(description="Distinct resolved assistant targets.")
    ]


class JobList(BaseModel):
    result: list[JobSummary] = Field(
        description="Matching job summaries ordered from newest to oldest."
    )


class JobDetails(BaseModel):
    """Full project job, including provider data when available."""

    model_config = ConfigDict(extra="allow")
    id: str = Field(description="Job id for status, control and artifact requests.")
    thread: str = Field(description="Conversation id for a subsequent ask or submit.")
    state: str = Field(
        description="Queue state. Use control to resume a paused job or reply to a waiting inbox item."
    )
    items: list[dict[str, Any]] = Field(
        description="Ordered requests. Each has a state, target and prompt. Completed steps include the answer, any output path, and image dimensions when applicable."
    )
    error: str = Field(
        description="Failure or pause reason if available, otherwise empty."
    )


class ModelOption(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: str = Field(description="Use this model id or Claude alias on the same target.")
    efforts: list[str] = Field(
        description="Supported reasoning levels for this model. Omit effort when empty."
    )


class Capabilities(BaseModel):
    model_config = ConfigDict(extra="allow")
    target: str = Field(description="Requested client route.")
    runtimes: dict[str, Any] = Field(
        description="Discovery and availability information for Claude Code and Codex."
    )
    modes: list[str] = Field(
        description="Supported session types. An empty list indicates the client is unavailable."
    )
    models: list[ModelOption] = Field(
        description="Codex model options or suggested Claude aliases. A Codex entry marked default is the client's preferred model."
    )
    note: str = Field(
        description="Provider limitations or guidance when the client cannot run."
    )


class ExportedFile(BaseModel):
    output: str = Field(description="New project-relative path of the restored file.")
    sha256: str = Field(description="Hex digest of the restored file contents.")


class ImageSlot(BaseModel):
    src: str | None = Field(description="Raw img src attribute, null if absent.")
    alt: str = Field(description="Alternative text, empty if absent or decorative.")
    width: int = Field(description="Rendered width in CSS pixels.")
    height: int = Field(description="Rendered height in CSS pixels.")
    missing: bool = Field(
        description="No natural image width at capture time. Lazy loading can cause this."
    )
    fit: str = Field(description="Computed CSS object-fit used to size the image.")


class PageCapture(BaseModel):
    candidate: str = Field(
        description="Project path of the substituted image. Empty for the original page."
    )
    width: int = Field(description="Viewport width in CSS pixels, 1440 or 390.")
    output: str = Field(
        description="Project-relative PNG path. Pass this as screenshot to asset_plan."
    )
    slots: list[ImageSlot] = Field(
        description="First 80 img elements on the original page. Empty for substitutions."
    )


class PageReview(BaseModel):
    previews: list[PageCapture] = Field(
        description="Desktop then mobile. Each group starts with the original page followed by candidates in request order."
    )


class PresetList(RootModel[dict[str, Preset]]):
    """Saved preset names mapped to the full style, ratio and folder settings."""


OUTPUTS = {
    "routing": Capabilities,
    "jobs": JobList,
    "status": JobDetails,
    "ask_chatgpt": JobDetails,
    "ask_claude": JobDetails,
    "submit": JobSummary,
    "control": JobSummary,
    "asset_plan": JobSummary,
    "presets": PresetList,
    "export": ExportedFile,
    "review": PageReview,
}
