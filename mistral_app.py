import os
import json
from dotenv import load_dotenv
from mistralai.client import Mistral

load_dotenv()

# Updated Client Initialization
client = Mistral(api_key=os.getenv("MISTRAL_API_KEY"))

# Function


def get_weather(city: str):
    """Mock function to return weather data for a city."""
    weather_data = {
        "Nairobi": "Sunny, 25°C",
        "Johannesburg": "Cloudy, 18°C",
        "London": "Rainy, 10°C"
    }
    return weather_data.get(city, "Weather data not available")


# Tool schema
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        }
    }
]

user_input = "What's the weather in Nairobi?"
messages = [{"role": "user", "content": user_input}]

# First call: Using client.chat.complete
response = client.chat.complete(
    model="mistral-small-latest",
    messages=messages,
    tools=tools
)

message = response.choices[0].message

# Check tool call
if message.tool_calls:
    tool_call = message.tool_calls[0]
    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)

    if function_name == "get_weather":
        result = get_weather(arguments["city"])
    else:
        result = "Function not recognized"

    # Add the assistant's tool call message to the history
    messages.append(message)

    # Add the tool result message (Must include tool_call_id)
    messages.append({
        "role": "tool",
        "name": function_name,
        "content": result,
        "tool_call_id": tool_call.id  # CRITICAL for the new SDK
    })

    # Second call
    second_response = client.chat.complete(
        model="mistral-small-latest",
        messages=messages
    )

    print(second_response.choices[0].message.content)
else:
    print(message.content)
