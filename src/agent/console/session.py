from dataclasses import dataclass, field
from pathlib import Path

from agent.console import slash
from agent.console.prompt import build_prompt_session
from agent.console.renderer import stream
from agent.console.transport import AgentClient


@dataclass
class Turn:
    user: str
    agent: str


@dataclass
class ChatSession:
    client: AgentClient
    socket_path: Path
    session_id: str | None = None
    history: list[Turn] = field(default_factory=list)

    async def run(self) -> None:
        await self.client.connect()
        self._print_banner()
        prompt = build_prompt_session()
        try:
            while True:
                try:
                    line = await prompt.prompt_async()
                except (EOFError, KeyboardInterrupt):
                    break

                line = line.strip()
                if not line:
                    continue

                if line.startswith("/"):
                    try:
                        slash.dispatch(line, self)
                    except EOFError:
                        break
                    continue

                messages: list[dict[str, str]] = []
                for turn in self.history:
                    messages.append({"role": "user", "content": turn.user})
                    messages.append({"role": "assistant", "content": turn.agent})
                messages.append({"role": "user", "content": line})
                try:
                    reply = await stream(self.client.send(messages))
                except KeyboardInterrupt:
                    print("\n(turn cancelled)")
                    continue
                self.history.append(Turn(user=line, agent=reply))
        finally:
            await self.client.close()
            print("Goodbye.")

    def _print_banner(self) -> None:
        print(f"Connected to agent at {self.socket_path}")
        print("Type your message. Use /help for commands, /exit to quit.\n")
