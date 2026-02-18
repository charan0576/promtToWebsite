#!/usr/bin/env python3
"""
Coder Buddy - Your AI Programming Assistant
Powered by GROQ + Llama 3.3 70B
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

from agent.graph import CoderBuddyAgent

BANNER = """
╔══════════════════════════════════════════════════════╗
║            🤖  CODER BUDDY  🤖                       ║
║        Your AI Programming Assistant                 ║
║        Powered by GROQ + Llama 3.3 70B              ║
╠══════════════════════════════════════════════════════╣
║  Commands:                                           ║
║    clear  →  Clear conversation history              ║
║    exit   →  Quit                                    ║
╠══════════════════════════════════════════════════════╣
║  🌐  Website/App requests auto-saved to:             ║
║      📁  generated_websites/                         ║
╠══════════════════════════════════════════════════════╣
║  Example requests:                                   ║
║   • "build a chess game"                             ║
║   • "make a todo app"                                ║
║   • "create a snake game"                            ║
║   • "build an expense tracker"                       ║
║   • "make a calculator"                              ║
║   • "create a music visualizer"                      ║
╚══════════════════════════════════════════════════════╝
"""


def main():
    print(BANNER)

    try:
        agent = CoderBuddyAgent()
        print("✅ Connected to GROQ API successfully!\n")
    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        sys.exit(1)

    print("💬 Start chatting! (type 'exit' to quit)\n")
    print("─" * 54)

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "bye"):
                print("\n👋 Goodbye! Happy coding!")
                break

            if user_input.lower() == "clear":
                agent.clear_history()
                continue

            print("\nCoder Buddy: ", end="", flush=True)
            response = agent.chat(user_input)
            print(response)
            print("─" * 54)

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again.")


if __name__ == "__main__":
    main()
