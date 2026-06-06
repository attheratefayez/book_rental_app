import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class EmailProvider(ABC):
    @abstractmethod
    async def send(self, to: str, subject: str, body: str) -> None: ...


class ConsoleEmailProvider(EmailProvider):
    async def send(self, to: str, subject: str, body: str) -> None:
        logger.info("=== EMAIL ===")
        logger.info("To: %s", to)
        logger.info("Subject: %s", subject)
        logger.info("Body:\n%s", body)
        logger.info("=== END ===")


class SmtpEmailProvider(EmailProvider):
    def __init__(self, host: str, port: int, user: str, password: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password

    async def send(self, to: str, subject: str, body: str) -> None:
        logger.info("SMTP send to %s (not implemented)", to)
