"""
    This example demonstrates how to use OpenAI's function calling 
    capabilities to create a simple weather bot. 
    The bot can respond to user queries about the weather in specific 
    cities by calling a predefined function that returns weather data.
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Step 1: Define function


def get_weather(city: str):
    """Mock function to return weather data for a city."""
    weather_data = {
        "Nairobi": "Sunny, 25°C",
        "Johannesburg": "Cloudy, 18°C",
        "London": "Rainy, 10°C"
    }
    return weather_data.get(city, "Weather data not available")


# Step 2: Tool schema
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

# Step 3: User input
user_input = "What's the weather in Nairobi?"

# Step 4: Send to model
response = client.chat.completions.create(
    model="gpt-5",
    messages=[
        {"role": "user", "content": user_input}
    ],
    tools=tools
)

message = response.choices[0].message

# Step 5: Check if function call is needed
if message.tool_calls:
    tool_call = message.tool_calls[0]

    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)

    # Step 6: Call function
    if function_name == "get_weather":
        result = get_weather(arguments["city"])
    else:
        result = "Function not recognized"

    # Step 7: Send result back to model
    second_response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "user", "content": user_input},
            message,
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            }
        ]
    )

    print(second_response.choices[0].message.content)

else:
    print(message.content)
