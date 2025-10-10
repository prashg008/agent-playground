# Simple Agent Chat

This project is a simple web-based chat application with a Python backend using the FastAPI framework.

## Features

*   **Web-based chat interface:** A simple HTML page with a chat window to interact with the agent.
*   **FastAPI backend:** A Python backend built with FastAPI to handle chat requests.
*   **Large Language Model (LLM) integration:** Uses Google's Gemini-1.5-Flash model via the `langchain` library to power the conversational agent.
*   **Tool-using agent:** The agent can use tools to get weather information and find restaurants.
*   **Session management:** The chat history is maintained for each user session.

## How to Run

1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Set up your Google API key:**
    Make sure you have a Google API key with the Gemini API enabled. Set it as an environment variable:
    ```bash
    export GOOGLE_API_KEY="YOUR_API_KEY"
    ```
3.  **Run the backend server:**
    ```bash
    uvicorn main:app --reload
    ```
4.  **Open the web interface:**
    Open your web browser and go to `http://127.0.0.1:8000/static/index.html`.

## Project Structure

*   `main.py`: The FastAPI backend application.
*   `index.html`: The frontend chat interface.
*   `.gitignore`: Standard Python gitignore file.
*   `README.md`: This file.
