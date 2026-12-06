import json
import os

import requests
from openai import OpenAI
from pydantic import BaseModel, Field

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
messages = []

system_prompt = "You are a helpful weather assistant."

"""
docs: https://platform.openai.com/docs/guides/function-calling
"""

# --------------------------------------------------------------
# Define the tool (function) that we want to call
# --------------------------------------------------------------


def get_weather(latitude, longitude):
    """This is a publically available API that returns the weather for a given location."""
    response = requests.get(
        f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )
    data = response.json()
    return data["current"]


def get_sunset(latitude, longitude):
    response = requests.get(
        f"https://api.sunrisesunset.io/json?lat={latitude}&lng={longitude}"
    )
    data = response.json()
    return data["results"]


def call_function(name, args):
    # NOTES: tools.function.name is not the same as the actual python function name
    # This is for further process.
    if name == "res_get_weather":
        return get_weather(**args)
    if name == "res_get_sunset":
        return get_sunset(**args)


def system_message(message):
    return {"role": "system", "content": message}


def user_message(message):
    return {"role": "user", "content": message}


def tool_message(tool_call_id, message):
    return {"role": "tool", "tool_call_id": tool_call_id, "content": message}


# --------------------------------------------------------------
# Step 1: Call model with get_weather tool defined
# --------------------------------------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "res_get_weather",
            "description": "Get current temperature for provided coordinates in celsius.",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"},
                },
                "required": ["latitude", "longitude"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "res_get_sunset",
            "description": "to get the sunset for provided coordinates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"},
                },
                "required": ["latitude", "longitude"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
]

# append the system message first
messages.append(system_message(system_prompt))

# then append user query
messages.append(
    user_message("Will it be colder thant 10 celsius after sunset in Paris?")
)

completion = client.chat.completions.create(
    model="gpt-4o",
    messages=messages,
    # Tools here is called provided the tool definition, not the function definition
    #
    # Tool def: `get_res_weather` parameters defined are `latitude`, `longitude`
    # marked required for the python function
    tools=tools,
)

# --------------------------------------------------------------
# Step 2: Model decides to call function(s)
# --------------------------------------------------------------

completion.model_dump()

# --------------------------------------------------------------
# Step 3: Execute get_weather function
# --------------------------------------------------------------

# append first the message
messages.append(completion.choices[0].message)

# then for each tool call, find the tool
for tool_call in completion.choices[0].message.tool_calls:
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)

    result = call_function(name, args)
    messages.append(tool_message(tool_call.id, json.dumps(result)))

# --------------------------------------------------------------
# Step 4: Supply result and call model again
# --------------------------------------------------------------


class WeatherResponse(BaseModel):
    temperature: float = Field(
        description="The current temperature in celsius for the given location."
    )
    response: str = Field(
        description="A natural language response to the user's question."
    )


completion_2 = client.beta.chat.completions.parse(
    model="gpt-4o",
    messages=messages,
    tools=tools,
    response_format=WeatherResponse,
    max_tokens=100,
)

# --------------------------------------------------------------
# Step 5: Check model response
# --------------------------------------------------------------

final_response = completion_2.choices[0].message.parsed

print(final_response.response)
