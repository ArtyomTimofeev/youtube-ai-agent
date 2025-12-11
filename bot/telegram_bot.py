import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import logging
from pathlib import Path
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ContentType
from dotenv import load_dotenv
from coordinators.multi_agent_coordinator import MultiAgentCoordinator

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is not set in .env file")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env file")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

AUDIO_DIR = Path("telegram_audio")
AUDIO_DIR.mkdir(exist_ok=True)

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я AI agent для создания SEO-оптимизированных названий, описаний для Youtube videos и также создаю посты в X.\n\n"
        "Отправь мне аудиофайл, и я сгенерирую для него метаданные!"
    )

@dp.message(lambda message: message.content_type in [ContentType.VOICE, ContentType.AUDIO])
async def handle_audio(message: types.Message):
    try:
        status_msg = await message.answer("⏳ Загружаю аудио...")

        if message.voice:
            file_id = message.voice.file_id
            file_name = f"voice_{message.from_user.id}_{message.message_id}.ogg"
        elif message.audio:
            file_id = message.audio.file_id
            original_name = message.audio.file_name or "audio.mp3"
            file_extension = Path(original_name).suffix or ".mp3"
            file_name = f"audio_{message.from_user.id}_{message.message_id}{file_extension}"
        else:
            await status_msg.edit_text("❌ Неподдерживаемый формат файла")
            return

        file_path = AUDIO_DIR / file_name

        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, destination=file_path)

        await status_msg.edit_text("🎯 Аудио загружено! Начинаю обработку...")

        await status_msg.edit_text("🤖 Транскрибирую аудио и генерирую метаданные...")

        try:
            coordinator = MultiAgentCoordinator(str(file_path))
            content = await coordinator.process_content()

            response = (
                f"✅ **Обработка завершена!**\n\n"
                f"📝 **Название:**\n`{content.title}`\n\n"
                f"📄 **Описание:**\n{content.description}\n\n"
                f"📱 **Пост для Threads:**\n{content.thread_post}"
            )

            if len(response) > 4096:
                for i in range(0, len(response), 4096):
                    await message.answer(response[i:i+4096], parse_mode="Markdown")
            else:
                await message.answer(response, parse_mode="Markdown")

            await status_msg.delete()

        except FileNotFoundError:
            await status_msg.edit_text("❌ Ошибка: не удалось найти аудиофайл")
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
            await status_msg.edit_text(f"❌ Ошибка при обработке: {str(e)}")

        finally:
            if file_path.exists():
                file_path.unlink()

    except Exception as e:
        logger.error(f"Error handling audio: {e}")
        await message.answer(f"❌ Произошла ошибка: {str(e)}")

@dp.message()
async def handle_other(message: types.Message):
    await message.answer(
        "ℹ️ Я понимаю только голосовые сообщения и аудиофайлы.\n"
        "Отправьте мне аудио, и я создам для него YouTube метаданные!"
    )

async def main():
    logger.info("Starting bot...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())