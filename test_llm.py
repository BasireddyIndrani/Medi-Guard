"""
Ollama Connectivity Test Script for MediGuard Flow.
Queries the local Ollama instance to test if the configured model is running and responding.
"""

import os
import sys
import tools.llm
from tools.llm import get_llm


def main():
    # 1. Initialize the LLM client
    print("--- 1. Initializing ChatOllama Client ---")
    try:
        llm = get_llm()
        print(f"Using llm.py from: {os.path.abspath(tools.llm.__file__)}")
        print(f"Client initialised successfully. Target Model: {llm.model}\n")
    except Exception as e:
        print(f"Initialization Failure: {str(e)}")
        sys.exit(1)

    # 2. Define the test query
    prompt = "What is hypertension? Explain in simple English."
    print("--- 2. Sending Query to Ollama ---")
    print(f"Prompt: '{prompt}'")
    print("Waiting for response (this may take a few seconds on first load)...")

    # 3. Invoke LLM and handle potential connectivity errors
    try:
        response = llm.invoke(prompt)
        print("\n--- 3. LLM Response ---")
        print(response.content.strip())
        print("-----------------------")
        print("\nOllama connectivity test: SUCCESS")
    except Exception as e:
        model_name = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
        print(f"\nConnection Error: Failed to communicate with the local Ollama service.")
        print(f"Error Details: {str(e)}")
        print("\nTroubleshooting Checks:")
        print("1. Ensure the Ollama application is running on your machine (check taskbar/menu).")
        print("2. Confirm the model is pulled locally by running this command in your terminal:")
        print(f"   ollama pull {model_name}")
        print("3. Check if the OLLAMA_BASE_URL in your .env points to the correct port (default: http://localhost:11434).")
        sys.exit(1)


if __name__ == "__main__":
    main()

