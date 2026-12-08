
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import (
    list_emails,
    get_email,
    classify_email,
    find_deadlines,
    draft_reply
)

# -----------------------------------------
# INITIALIZATION
# -----------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


# -----------------------------------------
# AVAILABLE PYTHON TOOLS
# -----------------------------------------

tool_functions = {
    "list_emails": list_emails,
    "get_email": get_email,
    "classify_email": classify_email,
    "find_deadlines": find_deadlines,
    "draft_reply": draft_reply
}


# -----------------------------------------
# GEMINI FUNCTION DECLARATIONS
# -----------------------------------------

email_tools = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="list_emails",
                description="Retrieve emails, optionally filtered by category.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "category": types.Schema(
                            type=types.Type.STRING
                        )
                    }
                )
            ),

            types.FunctionDeclaration(
                name="get_email",
                description="Retrieve a specific email using its ID.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "email_id": types.Schema(
                            type=types.Type.INTEGER
                        )
                    },
                    required=["email_id"]
                )
            ),

            types.FunctionDeclaration(
                name="classify_email",
                description="Classify an email by category, urgency and reply requirement.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "email_id": types.Schema(
                            type=types.Type.INTEGER
                        )
                    },
                    required=["email_id"]
                )
            ),

            types.FunctionDeclaration(
                name="find_deadlines",
                description="Find deadlines mentioned in a specific email.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "email_id": types.Schema(
                            type=types.Type.INTEGER
                        )
                    },
                    required=["email_id"]
                )
            ),

            types.FunctionDeclaration(
                name="draft_reply",
                description="Create a reply draft for a specific email. Never send it.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "email_id": types.Schema(
                            type=types.Type.INTEGER
                        )
                    },
                    required=["email_id"]
                )
            )
        ]
    )
]


# -----------------------------------------
# COMPACT TOOL RESULTS
# -----------------------------------------

def compact_tool_result(function_name, result):

    if function_name == "list_emails" and isinstance(result, list):

        compact_emails = []

        for email in result[:25]:

            compact_email = {
                key: email[key]
                for key in [
                    "id",
                    "subject",
                    "sender",
                    "from",
                    "date"
                ]
                if key in email
            }

            if email.get("body"):
                compact_email["body"] = email["body"][:200]

            compact_emails.append(compact_email)

        return compact_emails

    return result


# -----------------------------------------
# AI AGENT
# -----------------------------------------

def ask_agent(user_message):

    try:

        chat = client.chats.create(
            model=MODEL_NAME,
            config=types.GenerateContentConfig(
                tools=email_tools,
                system_instruction=(
                    "You are MailMind, an intelligent email management assistant. "

                    "Understand the user's request and select the appropriate "
                    "Python function to perform the task. "

                    "Use list_emails to retrieve emails. "
                    "Use get_email to retrieve a specific email. "
                    "Use classify_email to check category, urgency and reply requirements. "
                    "Use find_deadlines to identify deadlines. "
                    "Use draft_reply to prepare email replies. "

                    "Never invent email information or deadlines. "
                    "Use the actual results returned by the Python tools. "
                    "Never claim an email has been sent. "

                    "Respond in clear, natural and concise language."
                )
            )
        )

        response = chat.send_message(user_message)

        for iteration in range(5):

            function_calls = response.function_calls

            if not function_calls:
                return response.text or "I couldn't generate a response."

            function_responses = []

            for function_call in function_calls:

                function_name = function_call.name
                arguments = dict(function_call.args or {})

                if function_name not in tool_functions:

                    result = {
                        "error": f"Unknown function: {function_name}"
                    }

                else:

                    try:
                        result = tool_functions[function_name](**arguments)

                        result = compact_tool_result(
                            function_name,
                            result
                        )

                    except Exception as tool_error:

                        result = {
                            "error": str(tool_error)
                        }

                function_responses.append(
                    types.Part.from_function_response(
                        name=function_name,
                        response={
                            "result": result
                        }
                    )
                )

            response = chat.send_message(
                function_responses
            )

        return "Maximum tool-call limit reached."

    except Exception as error:

        error_message = str(error)

        print("\nMAILMIND AGENT ERROR:")
        print(error_message)

        if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:
            return f"Gemini quota error: {error_message}"

        if "503" in error_message or "UNAVAILABLE" in error_message:
            return f"Gemini service error: {error_message}"

        return f"Agent error: {error_message}"
