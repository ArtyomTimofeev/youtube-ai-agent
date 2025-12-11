#!/usr/bin/env python3
"""
Run the Telegram bot from the root directory
"""
import asyncio
from bot.telegram_bot import main

if __name__ == "__main__":
    asyncio.run(main())