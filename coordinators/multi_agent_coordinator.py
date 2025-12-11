import asyncio
from agents import Runner
from ai_agents.youtube_agent import youtube_agent
from ai_agents.threads_agent import threads_agent
from models import CompleteVideoContent

class MultiAgentCoordinator:
    def __init__(self, audio_filename: str):
        self.audio_filename = audio_filename

    async def process_content(self) -> CompleteVideoContent:
        """
        Deterministic workflow:
        1. YouTube agent processes audio -> gets title & description
        2. Threads agent uses description -> creates social post
        """
        #first step
        youtube_result = await Runner.run(
            youtube_agent,
            input=self.audio_filename
        )
        video_metadata = youtube_result.final_output

        #second step
        threads_result = await Runner.run(
            threads_agent,
            input=video_metadata.description
        )
        thread_post = threads_result.final_output

        #combined results
        return CompleteVideoContent(
            title=video_metadata.title,
            description=video_metadata.description,
            thread_post=thread_post.content
        )