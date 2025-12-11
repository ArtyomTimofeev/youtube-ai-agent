from pydantic import BaseModel, Field

class VideoMetadata(BaseModel):
    title: str = Field(description="Цепляющее название для YouTube видео")
    description: str = Field(description="Подробное SEO описание для YouTube видео")

class ThreadPost(BaseModel):
    content: str = Field(description="Короткий пост о видео (максимум 30 слов)")

class CompleteVideoContent(BaseModel):
    title: str = Field(description="YouTube видео название")
    description: str = Field(description="YouTube видео описание")
    thread_post: str = Field(description="Короткий пост для соцсетей")