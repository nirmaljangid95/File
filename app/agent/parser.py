
import os

from dotenv import load_dotenv
from groq import Groq
from langchain_groq import ChatGroq

from app.agent.schemas import FilePlan

load_dotenv(override=True)


class AICommandParser:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY missing in .env file.")

        client = Groq(api_key=api_key)

        models = client.models.list()

        preferred_models = [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile",
        ]

        available_models = {
            model.id for model in models.data
        }

        selected_model = next(
            (
                model for model in preferred_models
                if model in available_models
            ),
            None
        )

        if not selected_model:
            raise ValueError("No supported chat model found.")

        print(f"Selected Groq Model: {selected_model}")

        # IMPORTANT: Keep this inside __init__
        self.model = ChatGroq(
            model=selected_model,
            temperature=0,
            api_key=api_key,
            max_retries=2
        )

        self.planner = self.model.with_structured_output(
            FilePlan
        )

    def parse(self, command: str) -> FilePlan:

        if not command.strip():
            raise ValueError("Please enter a command.")

        messages = [
            (
                "system",
                """
                You are an AI file and folder creation planner.

                Understand Hindi, Hinglish and English.

                Convert user instructions into a structured FilePlan.

                Rules:
                1. Only create files and folders.
                2. Never delete existing files.
                3. Never overwrite existing files.
                4. Never generate absolute paths.
                5. Never use .. in paths.
                6. Include all parent directories.
                7. Do not generate file contents.
                8. Never execute terminal commands.
                9. Ignore unrelated requests.
                10. Return empty arrays if no creation is requested.
                11. Paths must be relative to workspace root.
                """
            ),
            ("human", command)
        ]

        result = self.planner.invoke(messages)

        return FilePlan.model_validate(result)
