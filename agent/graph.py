import json
import os
from groq import Groq
from agent.prompts import SYSTEM_PROMPT
from agent.tools import TOOLS, TOOL_FUNCTIONS


class CoderBuddyAgent:
    """
    Agentic loop using GROQ with tool use.
    Handles tool calls, truncation detection, and conversation history.
    """

    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found. Please check your .env file.")
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        self.conversation_history = []
        self.max_tool_iterations = 10
        self.max_tokens = 8192

    def _call_llm(self, messages: list) -> object:
        """Call the GROQ API."""
        return self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            max_tokens=self.max_tokens,
            temperature=0.2,  # lower = more deterministic, fewer bugs
        )

    def _execute_tool(self, tool_name: str, tool_args: dict) -> str:
        """Execute a tool and return its result."""
        if tool_name not in TOOL_FUNCTIONS:
            return f"Error: Unknown tool '{tool_name}'"
        try:
            return str(TOOL_FUNCTIONS[tool_name](**tool_args))
        except Exception as e:
            return f"Tool error: {str(e)}"

    def _handle_truncated_html(self, messages: list, partial_args: dict) -> str:
        """
        When the model was cut off mid-HTML generation, ask it to continue
        and complete the file from where it stopped.
        """
        print("\n  ⚠️  Response was truncated — requesting continuation...")
        partial_html = partial_args.get("html_content", "")
        name = partial_args.get("name", "app")

        continuation_prompt = (
            f"Your HTML for '{name}' was cut off. "
            f"The file currently ends with:\n\n"
            f"...{partial_html[-300:]}\n\n"
            f"Continue EXACTLY from where it stopped and complete the rest of the HTML. "
            f"Output ONLY the continuation (no repeated content from before). "
            f"End with the closing </script></body></html> tags."
        )

        messages_copy = messages + [{
            "role": "user",
            "content": continuation_prompt
        }]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages_copy,
            max_tokens=self.max_tokens,
            temperature=0.1,
        )

        continuation = response.choices[0].message.content or ""
        # Merge partial + continuation and try to save
        complete_html = partial_html + "\n" + continuation
        result = TOOL_FUNCTIONS["save_website"](name=name, html_content=complete_html)
        print(f"  ✅ Continuation merged and saved.")
        return result

    def chat(self, user_message: str) -> str:
        """Process a user message and return the assistant's response."""
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.conversation_history

        # Track if a save_website was attempted but truncated
        pending_website = None

        for iteration in range(self.max_tool_iterations):
            response = self._call_llm(messages)
            choice = response.choices[0]
            message = choice.message
            finish_reason = choice.finish_reason

            # ── Tool call branch ──────────────────────────────────────────
            if message.tool_calls:
                messages.append({
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                })

                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name

                    # Parse arguments (handle truncated JSON too)
                    raw_args = tool_call.function.arguments
                    try:
                        tool_args = json.loads(raw_args)
                    except json.JSONDecodeError:
                        # Try to recover a truncated JSON by extracting what we have
                        tool_args = self._recover_truncated_args(raw_args, tool_name)

                    # Nice print
                    if tool_name == "save_website":
                        html_len = len(tool_args.get("html_content", ""))
                        print(f"\n  🔧 save_website(name={repr(tool_args.get('name',''))}, html={html_len} chars)")
                        pending_website = tool_args  # save for truncation check
                    else:
                        args_str = ", ".join(f"{k}={repr(v)}" for k, v in tool_args.items())
                        print(f"\n  🔧 {tool_name}({args_str})")

                    tool_result = self._execute_tool(tool_name, tool_args)

                    # Check if HTML was flagged as incomplete by save_website
                    if tool_name == "save_website" and "⚠️ INCOMPLETE" in tool_result:
                        print("  ⚠️  HTML appears incomplete — attempting continuation fix...")
                        fix_result = self._handle_truncated_html(messages, tool_args)
                        tool_result = fix_result

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_result
                    })

            # ── Final text response ───────────────────────────────────────
            else:
                final_content = message.content or ""

                # If model output was cut off on final text (rare), note it
                if finish_reason == "length":
                    final_content += "\n\n⚠️ Response was cut off due to length."

                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_content
                })

                return final_content

        return "Reached maximum iterations. The task may be too complex — try breaking it into steps."

    def _recover_truncated_args(self, raw: str, tool_name: str) -> dict:
        """Best-effort recovery when JSON arguments are truncated."""
        result = {}
        try:
            # Try to extract name field
            if '"name"' in raw:
                import re
                name_match = re.search(r'"name"\s*:\s*"([^"]*)"', raw)
                if name_match:
                    result["name"] = name_match.group(1)

            # For save_website, extract whatever html_content we have
            if tool_name == "save_website" and '"html_content"' in raw:
                start = raw.find('"html_content"')
                # Find the opening quote of the value
                val_start = raw.find('"', start + len('"html_content"') + 1)
                if val_start != -1:
                    content = raw[val_start + 1:]
                    result["html_content"] = content  # partial, will be caught by validator
        except Exception:
            pass
        return result

    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
        print("✅ Conversation history cleared.")
