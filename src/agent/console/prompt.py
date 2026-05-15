from prompt_toolkit import PromptSession
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.styles import Style

STYLE = Style.from_dict({
    "prompt": "bold ansicyan",
})


def build_key_bindings() -> KeyBindings:
    kb = KeyBindings()

    # Enter submits; Esc-Enter (Meta-Enter) inserts a newline.
    @kb.add("enter")
    def _(event):
        event.current_buffer.validate_and_handle()

    @kb.add("escape", "enter")
    def _(event):
        event.current_buffer.insert_text("\n")

    return kb


def build_prompt_session() -> PromptSession:
    return PromptSession(
        message=[("class:prompt", "> ")],
        history=InMemoryHistory(),
        multiline=True,
        key_bindings=build_key_bindings(),
        style=STYLE,
    )
