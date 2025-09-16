from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
import requests
from ddgs import DDGS
from langchain.agents import create_react_agent, AgentExecutor
from langchain import hub
from dotenv import load_dotenv

load_dotenv()


# Custom DuckDuckGo search tool using ddgs
from langchain_core.tools import tool

@tool
def duckduckgo_search(query: str) -> str:
  """
  Search DuckDuckGo for the given query and return the top result snippet.
  """
  with DDGS() as ddgs:
    results = list(ddgs.text(query, max_results=10))
    if results:
      return results[0].get('body', 'No result found.')
    return 'No result found.'

@tool
def get_weather_data(city: str) -> str:
  """
  Fetches the current weather data for a given city using OpenWeatherMap API and always returns Celsius.
  """
  import os
  api_key = os.getenv("OPENWEATHERMAP_API_KEY")
  if not api_key:
    return "OpenWeatherMap API key not found. Please set OPENWEATHERMAP_API_KEY in your .env file."
  url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
  response = requests.get(url)
  if response.status_code == 200:
    data = response.json()
    temp = data['main']['temp']
    desc = data['weather'][0]['description']
    return f"The current temperature in {city} is {temp}°C with {desc}."
  else:
    return f"Weather data for {city} is unavailable."

llm = ChatOpenAI()

# Step 2: Pull the ReAct prompt from LangChain Hub
prompt = hub.pull("hwchase17/react")  # pulls the standard ReAct agent prompt

# Step 3: Create the ReAct agent manually with the pulled prompt
agent = create_react_agent(
  llm=llm,
  tools=[duckduckgo_search, get_weather_data],
  prompt=prompt
)

# Step 4: Wrap it with AgentExecutor
agent_executor = AgentExecutor(
  agent=agent,
  tools=[duckduckgo_search, get_weather_data],
  verbose=True,
  max_iterations=5
)

# What is the release date of Dhadak 2?
# What is the current temp of gurgaon
# Identify the birthplace city of Kalpana Chawla (search) and give its current temperature.

# Step 5: Invoke
response = agent_executor.invoke({"input": "Identify the birthplace city of Kalpana Chawla (search) and give its current temperature."})
print(response)

print(response['output'])