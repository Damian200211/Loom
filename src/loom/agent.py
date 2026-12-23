
import json
import os
from typing import Any, Dict, List, Tuple

from google import genai
from google.genai import types

from loom.prompts import get_full_system_prompt
from loom.tools import TOOL_REGISTRY


def extract_tool_invocation(text: str) -> List[Tuple[str, Dict[str, Any]]]:
    """Extract the tool invocation from the response."""
    invocations = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line.startswith("tool:"):
            continue
        try:
            after = line[len("tool:"):].strip()
            name, rest = after.split("(", 1)
            if not rest.endswith(")"):
                continue
            json_str = rest[:-1].strip()
            args = json.loads(json_str)
            invocations.append((name, args))
        except ValueError:
            continue
    return invocations




def execute_llm_call(conversation: List[Dict[str, str]]):
    """Execute a call to the LLM."""
    system_content = ""
    contents = []
    for msg in conversation:
        if msg["role"] == "system":
            system_content = msg["content"]
        else:
            role = "model" if msg["role"] == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})

    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config={
            "system_instruction": system_content,
            "max_output_tokens": 2000,
        },
    )
    return response.text or ""

def run_coding_agent_loop():
    print(get_full_system_prompt())
    conversation = [{
        "role": "system",
        "content": get_full_system_prompt()
    }]

    while True:
        try:
            user_iput = input("you: ")
            if not user_iput.strip():
                continue
        except (KeyboardInterrupt, EOFError):
            print("\nBye!")
            break

        conversation.append({
            "role": "user",
            "content": user_iput.strip()
        })

        while True:
            assistant_response = execute_llm_call(conversation)
            tool_invocations = extract_tool_invocation(assistant_response)
            if not tool_invocations:
                print(f"Assistant: {assistant_response}")
                conversation.append({
                    "role": "assistant",
                    "content": assistant_response
                })
                break
            print(f"Assistant: {assistant_response}")
            conversation.append({
                "role": "assistant",
                "content": assistant_response
            })
            for name, args in tool_invocations:
                print(name, args)
                tool = TOOL_REGISTRY[name]
                resp = []
                if name == "read_file":
                    resp = tool(args.get("filename", "."))
                elif name == "list_files":
                    resp = tool(args.get("path", "."))
                elif name == "edit_file":
                    resp = tool(args.get("path", "."),
                                args.get("old_str", ""),
                                args.get("new_str", ""))
                conversation.append({
                    "role": "user",
                    "content": f"tool_result({json.dumps(resp)})"
                })