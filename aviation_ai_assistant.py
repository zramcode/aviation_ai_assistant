from openai import OpenAI
import json
import requests
import uuid

client = OpenAI(api_key="<OPENAI_API_TOKEN>")
unique_id = str(uuid.uuid4())

def get_airport_info(airport_code):
    url = "https://api.aviationapi.com/v1/airports"
    querystring = {"apt":airport_code}
    response = requests.request("GET", url, params=querystring)
    return response.text

# Define the function to pass to tools
function_definition = [{"type": "function",
                        "function" : {"name": "get_airport_info",
                                      "description": "Retrieve specific information about an airport using its IATA or ICAO code.",
                                      "parameters": {"type": "object",
                                                     "properties": {"airport_code": {"type": "string"}},
                                                     "description": "The IATA or ICAO code of the airport to look up."},"result": {"type": "string"}} }]

# Call the Chat Completions endpoint 
response = client.chat.completions.create(
  model="gpt-4o-mini",
  messages=[
    {"role": "system", "content": "You are an AI assistant specialized in aviation. "
                "Your job is to extract the correct airport code (IATA or ICAO) from the user’s request "
                "and use it to call the 'get_airport_info' function to retrieve relevant airport information."},
    {"role": "user", "content": "I'm planning to land a plane in JFK airport in New York and would like to have the corresponding information."}],
  tools=function_definition,
  user = unique_id)

if response.choices[0].finish_reason=='tool_calls':
  function_call = response.choices[0].message.tool_calls[0].function
  # Check function name
  if function_call.name == "get_airport_info":
    # Extract airport code
    code = json.loads(function_call.arguments)["airport code"]
    airport_info = get_airport_info(code)
    print(airport_info)
  else:
    print("Apologies, I couldn't find any airport.")
else: 
  print("I am sorry, but I could not understand your request.")
