from typing import Dict, Any, List

from dotenv import load_dotenv
from openai import OpenAI

from .gmail_client import list_recent_emails, get_email_body, send_email
from .config import AppConfig

load_dotenv()

def get_openai_client() -> OpenAI:
    config = AppConfig.from_env()
    return OpenAI(api_key=config.openai_api_key)

TOOL_SPECS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "list_recent_emails",
            "description": "List recent emails from my Gmail inbox.",
            "parameters": {
                "type": "object",
                "properties": {
                    "max_results": {
                        "type": "integer",
                        "description": "Number of emails to list.",
                        "default": 10,
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_email_body",
            "description": "Get the plain text body of a specific email by Gmail message id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "message_id": {
                        "type": "string",
                        "description": "Gmail message id of the email to read.",
                    }
                },
                "required": ["message_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Send an email. Always ask the user for confirmation before using this.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string", "description": "Recipient email address."},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["to", "subject", "body"],
            },
        },
    },
]

def dispatch_tool_call(name: str, args: Dict[str, Any]) -> Any:
    """Dispatch a tool call from the model to our Python functions."""
    if name == "list_recent_emails":
        return list_recent_emails(**args)
    if name == "get_email_body":
        return get_email_body(**args)
    if name == "send_email":
        return send_email(**args)
    return {"error": f"Unknown tool {name}"}

def chat_loop():
    """Simple CLI loop that lets you talk to the Gmail agent."""
    client = get_openai_client()
    messages: List[Dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You are my personal Gmail assistant. "
                "You can view my inbox, summarize emails, and draft replies. "
                "You must always show me any email content you want to send and ask "
                "for explicit confirmation before sending."
            ),
        }
    ]

    print("=== Gmail Email Agent ===")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        messages.append({"role": "user", "content": user_input})

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=messages,
            tools=TOOL_SPECS,
        )

        item = response.output[0].content[0]

        if item.type == "tool_call":
            tool_call = item.tool_call
            tool_name = tool_call.function.name
            tool_args = tool_call.function.arguments or {}

            print(f"[Agent requests tool call: {tool_name} with {tool_args}]")

            # For send_email, ask for confirmation
            if tool_name == "send_email":
                print("Draft email details:")
                print(f"To: {tool_args.get('to')}")
                print(f"Subject: {tool_args.get('subject')}")
                print("Body:")
                print(tool_args.get("body"))
                confirm = input("Send this email? [y/N]: ").strip().lower()
                if confirm != "y":
                    tool_result = {"status": "cancelled", "reason": "User declined to send email."}
                else:
                    tool_result = dispatch_tool_call(tool_name, tool_args)
            else:
                tool_result = dispatch_tool_call(tool_name, tool_args)

            messages.append(
                {
                    "role": "tool",
                    "name": tool_name,
                    "content": str(tool_result),
                }
            )

            response2 = client.responses.create(
                model="gpt-4.1-mini",
                input=messages,
            )
            final_item = response2.output[0].content[0]
            reply_text = getattr(final_item, "text", str(final_item))
            messages.append({"role": "assistant", "content": reply_text})
            print("Agent:", reply_text)
        else:
            reply_text = getattr(item, "text", str(item))
            messages.append({"role": "assistant", "content": reply_text})
            print("Agent:", reply_text)
