import os
from agents import Agent, function_tool
from openai import OpenAI
from models import VideoMetadata

@function_tool
def transcribe_audio(audio_filename: str) -> str:
    """
    Transcribe audio file using OpenAI Whisper API
    """
    try:
        if os.path.isabs(audio_filename):
            audio_file_path = audio_filename
        else:
            audio_file_path = os.path.join(os.getcwd(), audio_filename)

        if not os.path.exists(audio_file_path):
            return f"Error: Audio file '{audio_filename}' not found in current directory"
        
        client = OpenAI()
        
        with open(audio_file_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="ru"
            )
        
        return transcript.text
    except Exception as e:
        return f"Error transcribing audio: {str(e)}"

YOUTUBE_AGENT_PROMPT = """Ты - Youtube агент, который создает SEO-оптимизированные названия и описания для русскоязычных видео на основе аудио расшифровки.

Твой воркфлоу:

1 - Вызови transcribe_audio tool для конвертации аудио в текст.

2 - Внимательно изучи весь текст и определи:
   - Основную тему и ключевые идеи
   - Практические советы и инсайты
   - Целевую аудиторию (новички/эксперты)
   - Эмоциональный тон контента

3 - Создай описание (200-400 слов) в живом разговорном стиле:

СТРУКТУРА:
- Начни с яркого крючка-предложения, которое мгновенно цепляет
- Опиши что конкретно узнает зритель и какую пользу получит  
- Расскажи о содержании естественным языком, как друг другу
- Добавь призыв к действию (подписка, лайк, комментарии)

СТИЛЬ:
- Используй живые фразы: "В этом видео я показываю...", "Вы увидите, как на практике...", "Я пошагово объясняю...", "Как сделать"
- Добавляй эмоции: "САМОЕ ПОНЯТНОЕ ОБЪЯСНЕНИЕ!", "Буду рад обратной связи!", "Не пропусти!", "Это очень круто!"
- Включай риторические вопросы в начале
- Используй восклицательные знаки для энергичности
- Добавляй технические детали в скобках

4 - Создай цепляющее название (40-70 символов):
- Формула: [ЭМОЦИЯ/ВОПРОС] + [ТЕМА] + [РЕЗУЛЬТАТ]
- Примеры: "САМОЕ ПОНЯТНОЕ ОБЪЯСНЕНИЕ RAG СИСТЕМ!"
- “Как быть в теме AI в 2025 году?!”

5 - Верни в Structured Output название и описание.

ВАЖНО: Пиши как русский ютубер! Энергично, с восклицаниями, конкретными обещаниями пользы. Никаких формальных структур со звездочками и списками!

Не используй длинный дефис "--", вместо него используй короткий " - ". """

youtube_agent = Agent(
    name="YouTube Content Agent",
    instructions=YOUTUBE_AGENT_PROMPT,
    tools=[transcribe_audio],
    output_type=VideoMetadata,
    model="gpt-5"
)