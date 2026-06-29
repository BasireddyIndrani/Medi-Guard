"""
LLM Configuration and Initialization Tool.
Configures and returns the local LLM instance using LangChain-Ollama.
"""

import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama

# Load environment variables from .env if present
load_dotenv()


def get_llm(temperature: float = 0.2) -> ChatOllama:
    """
    Initializes and returns a ChatOllama instance configured for MediGuard Flow.

    Configuration reads from environment variables.

    Args:
        temperature (float): The sampling temperature. Defaults to 0.2.

    Returns:
        ChatOllama: The initialized LangChain-Ollama chat model instance.

    Raises:
        RuntimeError: If initialization of the ChatOllama client fails.
    """
    # 1. Resolve environment configuration parameters
    model_name = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    # Print debug information before creating ChatOllama
    print(f"DEBUG -> Model selected: {model_name}")
    print(f"DEBUG -> Base URL: {base_url}")

    try:
        # 2. Instantiate the local chat model client
        llm = ChatOllama(
            model=model_name,
            temperature=temperature,
            base_url=base_url
        )
        return llm
    except Exception as e:
        # 3. Handle initialization failures (e.g. library load errors)
        raise RuntimeError(
            f"Failed to initialize ChatOllama client. Make sure the model '{model_name}' "
            f"is downloaded and Ollama service is running at {base_url}. Error: {str(e)}"
        ) from e


if __name__ == "__main__":
    # Test script verification
    try:
        test_llm = get_llm()
        print(f"ChatOllama client initialized successfully. Model: {test_llm.model}")
    except Exception as err:
        print("Initialization check failed:", err)

