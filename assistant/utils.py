"""Shared helpers: error handling, input parsing, prompts, and rendering."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any

from rich.console import Console, RenderableType


def input_error(func: Callable[..., str]) -> Callable[..., str]:
    """Turn expected user errors raised by a handler into a message."""

    @wraps(func)
    def inner(*args: Any, **kwargs: Any) -> str:
        try:
            return func(*args, **kwargs)
        except ValueError as error:
            return str(error)

    return inner


def parse_input(user_input: str) -> tuple[str, ...]:
    """Split input into a lowercase command and its arguments."""
    parts = user_input.split()
    if not parts:
        return ("",)
    command, *args = parts
    return command.lower(), *args


def check_args(args: list[str], expected: int, usage: str) -> None:
    """Raise ValueError unless exactly `expected` arguments were given."""
    if len(args) != expected:
        raise ValueError(f"Invalid number of arguments. Usage: {usage}")


def ask(
    label: str,
    validator: Callable[[str], object] | None = None,
    required: bool = False,
) -> str:
    """Prompt until the user enters a valid value.

    Empty input returns "" for optional fields and is asked again for required
    ones. The validator must raise ValueError for invalid input; its return
    value is ignored. KeyboardInterrupt and EOFError propagate to the caller.
    """
    while True:
        value = input(f"{label}: ").strip()

        if not value:
            if not required:
                return ""
            print("This field is required.")
            continue

        if validator is not None:
            try:
                validator(value)
            except ValueError as error:
                print(error)
                continue

        return value


# One console for all tables, so they adapt to the terminal width.
console = Console()


def render(renderable: RenderableType) -> str:
    """Render a rich object, such as a table, to a string for printing.

    Handlers return text and main.py prints it, so tables are captured
    here instead of being printed directly.
    """
    with console.capture() as capture:
        console.print(renderable)
    return capture.get().rstrip("\n")
