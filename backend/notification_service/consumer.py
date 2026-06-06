import asyncio
import json
import logging

from notification_service.email_provider import ConsoleEmailProvider
from shared.config import settings
from shared.events import EventBus

logger = logging.getLogger(__name__)
email_provider = ConsoleEmailProvider()


async def handle_user_registered(event: dict):
    logger.info("User registered: %s", event.get("email"))
    await email_provider.send(
        to=event["email"],
        subject="Verify your email",
        body=f"Your verification token: {event['token']}",
    )


async def handle_rental_created(event: dict):
    logger.info("Rental created: %s", event.get("rental_id"))
    await email_provider.send(
        to=event["email"],
        subject="Book rented",
        body=f"You rented book {event['book_id']}. Due: {event['due_at']}",
    )


async def handle_rental_overdue(event: dict):
    logger.info("Rental overdue: %s", event.get("rental_id"))
    await email_provider.send(
        to=event["email"],
        subject="Book overdue",
        body=f"Book {event['book_id']} is {event['days_overdue']} days overdue.",
    )


EVENT_HANDLERS = {
    "user.registered": handle_user_registered,
    "rental.created": handle_rental_created,
    "rental.overdue": handle_rental_overdue,
}


async def start():
    bus = EventBus(settings.redis_url)
    await asyncio.gather(
        *(bus.subscribe(channel, handler) for channel, handler in EVENT_HANDLERS.items())
    )
