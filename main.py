from fastapi import FastAPI
from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import tool
from fastapi.staticfiles import StaticFiles

# --- CORRECT IMPORTS FOR MEMORY ---
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
# --- END CORRECT IMPORTS ---

# ... rest of your code
# --- END NEW IMPORTS ---

# It's best practice to load your API key from an environment variable for security.
try:
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash-latest", temperature=0.7)
except Exception as e:
    print(f"Error initializing Google Gemini client: {e}")
    llm = None

app = FastAPI()
app.mount("/static", StaticFiles(directory=".", html=True), name="static")


class ChatRequest(BaseModel):
    message: str
    session_id: str


# 1. Define your tool with the @tool decorator
@tool
def get_current_weather(location: str) -> str:
    """
    Simulates fetching the current weather for a given location.

    Args:
        location (str): The name of the city.

    Returns:
        str: A string with the weather information.
    """
    print(f"DEBUG: Executing tool `get_current_weather` for location: {location}")
    if location.lower() == "mumbai":
        return "The weather in Mumbai is 28°C with moderate humidity. There are chances of light rain."
    elif location.lower() == "new york":
        return "The weather in New York is 15°C and partly cloudy."
    elif location.lower() == "london":
        return "The weather in London is 10°C and a bit chilly with a slight breeze."
    else:
        return "I'm sorry, I don't have weather information for that location."


@tool
def find_restaurants(location: str, cuisine: str) -> str:
    """
    Finds restaurants of a specific cuisine in a given location.
    """
    print(f"DEBUG: Executing tool `find_restaurants` for {cuisine} cuisine in {location}.")

    # --- Add your mock logic here ---
    if "italian" in cuisine.lower() and "rome" in location.lower():
        return "I found 'Trattoria Romana' and 'Da Enzo al 29'."
    elif "mexican" in cuisine.lower() and "new york" in location.lower():
        return "I found 'Los Tacos No. 1' and 'El Cortez'."
    else:
        return "I'm sorry, I couldn't find any restaurants that match your criteria."


tools = [get_current_weather, find_restaurants]

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are a helpful and polite weather and restaurant assistant. Your goal is to provide accurate weather information and restaurant recommendations.
               If you don't know the answer to a question, you should ask the user for more information or suggest they use a relevant tool.
            """,
        ),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ]
)

agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# --- NEW MEMORY-RELATED CODE ---
# This is a simple in-memory store for chat histories.
# In a real app, you would use a database like Redis or a SQL database.
store = {}


def get_session_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]


# The memory-enabled chain
agent_with_memory = RunnableWithMessageHistory(
    agent_executor,
    get_session_history,
    input_messages_key="input",
)
# --- END NEW MEMORY-RELATED CODE ---


# The main chat endpoint, now expecting a session ID
@app.post("/chat")
async def chat(request: ChatRequest):
    if not llm:
        return {"content": "Google API key not found. Please set your GOOGLE_API_KEY environment variable."}

    user_message = request.message
    session_id = request.session_id

    # We now call the memory-enabled chain
    response = await agent_with_memory.ainvoke(
        {"input": user_message}, config={"configurable": {"session_id": session_id}}
    )

    return {"content": response["output"]}
