import asyncio
import logging

from notification_service.consumer import start

logging.basicConfig(level=logging.INFO)


async def main():
    logging.info("Notification Service started. Waiting for events...")
    await start()


if __name__ == "__main__":
    asyncio.run(main())
