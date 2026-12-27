"""Signal that the user chose to quit at a prompt (REQ-054)."""


class UserQuit(SystemExit):
    """End the command with status 0, and any complete run containing it."""

    def __init__(self) -> None:
        super().__init__(0)
