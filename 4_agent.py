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
    results = list(ddgs.text(query, max_results=1))
    if results:
      return results[0].get('body', 'No result found.')
    return 'No result found.'

@tool
def get_weather_data(city: str) -> str:
  """
  This function fetches the current weather data for a given city
  """
  url = f'https://api.weatherstack.com/current?access_key=f07d9636974c4120025fadf60678771b&query={city}'

  response = requests.get(url)

  return response.json()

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
response = agent_executor.invoke({"input": "What is the release date of Dhadak 2?"})
print(response)

print(response['output'])