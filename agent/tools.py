import os
import subprocess
import json
import glob
import re


def read_file(file_path: str) -> str:
    """Read the contents of a file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File '{file_path}' not found."
    except Exception as e:
        return f"Error reading file: {str(e)}"


def write_file(file_path: str, content: str) -> str:
    """Write content to a file."""
    try:
        os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to '{file_path}'."
    except Exception as e:
        return f"Error writing file: {str(e)}"


def save_website(name: str, html_content: str) -> str:
    """Save a generated website as a single HTML file in the generated_websites folder."""
    try:
        # Sanitize the name
        safe_name = re.sub(r'[^a-zA-Z0-9\s-]', '', name).strip()
        safe_name = re.sub(r'[\s]+', '-', safe_name).lower()
        safe_name = re.sub(r'-+', '-', safe_name).strip('-')
        if not safe_name:
            safe_name = "generated-website"

        # ── Completeness validation ──────────────────────────────────────
        issues = []
        stripped = html_content.strip()

        if not stripped.lower().startswith('<!doctype'):
            issues.append("missing <!DOCTYPE html> at start")

        if '</html>' not in stripped.lower()[-200:]:
            issues.append("missing </html> closing tag — file appears truncated")

        if stripped.count('<script') != stripped.count('</script>'):
            issues.append(f"unbalanced <script> tags ({stripped.count('<script')} open, {stripped.count('</script>')} close)")

        if stripped.count('<style') != stripped.count('</style>'):
            issues.append(f"unbalanced <style> tags")

        # Check for obviously truncated JS (unbalanced braces is hard to check,
        # but check for abrupt end without closing tags)
        if len(stripped) > 100 and not stripped.endswith('>'):
            # Could be truncated mid-tag or mid-string
            last_100 = stripped[-100:]
            if '<' in last_100 and '>' not in last_100:
                issues.append("file appears to end mid-tag (possible truncation)")

        # If critical issues found, flag for the caller
        if any("truncated" in i or "missing </html>" in i for i in issues):
            return (
                f"⚠️ INCOMPLETE HTML — issues detected: {'; '.join(issues)}. "
                f"The file was NOT saved. Please provide the complete, valid HTML."
            )

        # ── Save the file ────────────────────────────────────────────────
        output_dir = os.path.join(os.getcwd(), "generated_websites")
        os.makedirs(output_dir, exist_ok=True)
        file_path = os.path.join(output_dir, f"{safe_name}.html")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        size_kb = len(html_content) / 1024
        warning = ""
        if issues:
            warning = f"\n⚠️ Minor warnings: {'; '.join(issues)}"

        return (
            f"✅ Website saved successfully!\n"
            f"📁 File: generated_websites/{safe_name}.html  ({size_kb:.1f} KB)\n"
            f"🌐 Double-click the file to open in your browser.{warning}"
        )
    except Exception as e:
        return f"Error saving website: {str(e)}"


def run_code(code: str, language: str = "python") -> str:
    """Execute Python code and return output."""
    if language.lower() != "python":
        return f"Error: Only Python execution is supported currently."
    try:
        result = subprocess.run(
            ["python", "-c", code],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = ""
        if result.stdout:
            output += f"Output:\n{result.stdout}"
        if result.stderr:
            output += f"Errors:\n{result.stderr}"
        return output if output else "Code executed with no output."
    except subprocess.TimeoutExpired:
        return "Error: Code execution timed out (30s limit)."
    except Exception as e:
        return f"Error running code: {str(e)}"


def list_files(directory: str = ".") -> str:
    """List files in a directory."""
    try:
        files = []
        for item in sorted(os.listdir(directory)):
            full_path = os.path.join(directory, item)
            if os.path.isdir(full_path):
                files.append(f"📁 {item}/")
            else:
                size = os.path.getsize(full_path)
                files.append(f"📄 {item} ({size} bytes)")
        return "\n".join(files) if files else "Directory is empty."
    except FileNotFoundError:
        return f"Error: Directory '{directory}' not found."
    except Exception as e:
        return f"Error listing files: {str(e)}"


def search_code(pattern: str, directory: str = ".", file_pattern: str = "*.py") -> str:
    """Search for a pattern in files."""
    try:
        results = []
        for filepath in glob.glob(os.path.join(directory, "**", file_pattern), recursive=True):
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                for i, line in enumerate(f, 1):
                    if pattern.lower() in line.lower():
                        results.append(f"{filepath}:{i}: {line.rstrip()}")
        if results:
            return "\n".join(results[:50])  # limit to 50 results
        return f"No matches found for '{pattern}'."
    except Exception as e:
        return f"Error searching: {str(e)}"


# Tool definitions for the GROQ API
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file from the filesystem.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the file to read."
                    }
                },
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file on the filesystem.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the file to write."
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to write to the file."
                    }
                },
                "required": ["file_path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_website",
            "description": "Save a generated website or app as a single self-contained HTML file (with embedded CSS and JavaScript) into the generated_websites folder. Use this whenever the user asks to build a website, app, game, dashboard, calculator, or any UI.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name of the website/app (e.g. 'todo app', 'weather dashboard', 'calculator'). This becomes the filename."
                    },
                    "html_content": {
                        "type": "string",
                        "description": "The complete single-file HTML content including embedded <style> CSS and <script> JavaScript."
                    }
                },
                "required": ["name", "html_content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_code",
            "description": "Execute Python code and return its output.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "The Python code to execute."
                    },
                    "language": {
                        "type": "string",
                        "description": "The programming language (currently only 'python' is supported).",
                        "default": "python"
                    }
                },
                "required": ["code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and directories in a given directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The directory to list. Defaults to current directory.",
                        "default": "."
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_code",
            "description": "Search for a text pattern in code files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "The pattern to search for."
                    },
                    "directory": {
                        "type": "string",
                        "description": "The directory to search in. Defaults to current directory.",
                        "default": "."
                    },
                    "file_pattern": {
                        "type": "string",
                        "description": "Glob pattern for files to search (e.g. '*.py', '*.js'). Defaults to '*.py'.",
                        "default": "*.py"
                    }
                },
                "required": ["pattern"]
            }
        }
    }
]

TOOL_FUNCTIONS = {
    "read_file": read_file,
    "write_file": write_file,
    "save_website": save_website,
    "run_code": run_code,
    "list_files": list_files,
    "search_code": search_code,
}
