import json
import os

from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".secrets", override=True)

from openai import OpenAI

from system_prompt import SYSTEM_PROMPT
from guardrails import check_guardrails
from memory import add_turn, get_history
from services.api_service import get_prime_rate
from services.semantic_search_service import search_knowledge_base
from services.calculator_service import calculate_monthly_payment, calculate_total_interest

client = OpenAI(default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')},
                api_key='any_value',
                base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1')
MODEL = "gpt-4o-mini"

def tool(name, description, params):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": params,
                "required": list(params.keys()),
            }
        }
    }

TOOLS = [
    tool("get_prime_rate", "Fetch current BoC overnight and prime rate.", {}),
    tool("search_knowledge_base", "Search finance knowledge base. Prefer to use to for any foundational question.", {
        "query": {"type": "string", "description": "Topic to search for."}
    }),
    tool("calculate_monthly_payment", "Calculate fixed monthly loan payment.", {
        "principal":   {"type": "number", "description": "Loan amount in dollars."},
        "annual_rate": {"type": "number", "description": "Annual rate as a percentage."},
        "term_years":  {"type": "integer", "description": "Loan term in years."},
    }),
    tool("calculate_total_interest", "Calculate total interest over loan life.", {
        "principal":   {"type": "number", "description": "Loan amount in dollars."},
        "annual_rate": {"type": "number", "description": "Annual rate as a percentage."},
        "term_years":  {"type": "integer", "description": "Loan term in years."},
    }),
]

def dispatch_tool(name: str, arguments: dict) -> str:
    if name == "get_prime_rate":
        return get_prime_rate()
    elif name == "search_knowledge_base":
        return search_knowledge_base(arguments.get("query", ""))
    elif name == "calculate_monthly_payment":
        return calculate_monthly_payment(
            principal=arguments["principal"],
            annual_rate=arguments["annual_rate"],
            term_years=arguments["term_years"],
        )
    elif name == "calculate_total_interest":
        return calculate_total_interest(
            principal=arguments["principal"],
            annual_rate=arguments["annual_rate"],
            term_years=arguments["term_years"],
        )
    else:
        return f"Unknown tool: {name}"

MAX_ITERATIONS_PER_REPLY = 5


def run_agent(user_message: str, memory: list) -> str:
    print(f"User message: {user_message}\n")
    blocked = check_guardrails(user_message)
    if blocked:
        add_turn(memory, "user", user_message)
        add_turn(memory, "assistant", blocked)
        return blocked

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += get_history(memory)
    messages.append({"role": "user", "content": user_message})
    
    add_turn(memory, "user", user_message)

    for _ in range(MAX_ITERATIONS_PER_REPLY):
        print(f"Messages for LLM: {str(messages)}\n")
        response = client.chat.completions.create(
            model=MODEL,
            tools=TOOLS,
            messages=messages,
        )
        response_message = response.choices[0].message
        finish_reason = response.choices[0].finish_reason
        print(f"LLM response: {str(response.choices[0])}\n")

        if finish_reason != "tool_calls" or not response_message.tool_calls:
            break

        messages.append(response_message)
        tool_msgs = []
        for tool_call in response_message.tool_calls:
            name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments or "{}")
            print(f"Tool call detected: {name} with arguments {arguments}")
            result = dispatch_tool(name, arguments)
            print(f"Tool result: {result}\n")
            tool_msg = {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            }
            messages.append(tool_msg)
            tool_msgs.append(tool_msg)
        memory.append([response_message] + tool_msgs)

    assistant_text = response_message.content or ""

    add_turn(memory, "assistant", assistant_text)

    return assistant_text
