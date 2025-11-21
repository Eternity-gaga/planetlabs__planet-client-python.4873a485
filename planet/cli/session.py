"""CLI HTTP/auth sessions."""

from planet.auth import Auth
from planet.http import Session


class CliSession(Session):
    """Session with CLI-specific auth and identifying header"""

    def __init__(self):
        """TODO: Implement this function"""
        super().__init__(auth=Auth.from_file())
        self.headers.update({'User-Agent': 'planet-cli'})
