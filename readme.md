# Hybrid AI College Chatbot

A 24/7 Multilingual AI Helpdesk that answers student questions by searching internal documents and performing live web scraping for up-to-date information.

## Project Architecture

This chatbot uses an intelligent, hybrid architecture to provide the most accurate answers. Based on the user's query, it decides whether to use its internal document knowledge base (RAG) or perform a live web search.

![Project Flowchart](final%20flow%20chart.png)

## Features

- **Dual-Pipeline AI Engine**: Intelligently switches between a private RAG system and a live web search.
- **RAG Document Search**: Answers questions based on a private knowledge base of college PDFs, ensuring data privacy for official information.
- **Live Web Search**: Uses the official Google Custom Search API and Selenium to find and scrape the live college website for dynamic content like news, events, or faculty details.
- **Image Scraping**: The web search feature retrieves and displays relevant images alongside the text answer.
- **Hybrid LLM Strategy**: Uses a local **Ollama (Llama 3)** model for the RAG pipeline and the powerful **Google Gemini API** for web content summarization.

## Technology Stack

| Category                | Technology                                    |
| :---------------------- | :-------------------------------------------- |
| **Frontend**            | React (or HTML/CSS/JS)                        |
| **Backend**             | Python (Flask)                                |
| **Databases**           | ChromaDB (Vector), MongoDB (Application)      |
| **RAG Pipeline**        | LangChain, Ollama (Llama 3), Hugging Face     |
| **Web Search Pipeline** | Google APIs (Custom Search, Gemini), Selenium |

## Setup and Installation

1.  **Clone the repository:**

    ```bash
    git clone <Your-GitHub-Repository-URL>
    ```

2.  **Create and activate a virtual environment:**

    ```bash
    python -m venv .venv
    # Windows
    .\.venv\Scripts\activate
    # macOS/Linux
    source .venv/bin/activate
    ```

3.  **Install the required dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your API Keys:**

    - Create a file named `.env` in the root directory.
    - Add your secret keys to this file:
      ```
      GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
      GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY"
      CUSTOM_SEARCH_ENGINE_ID="YOUR_SEARCH_ENGINE_ID"
      ```

5.  **Build the local faculty database (one-time step):**
    ```bash
    python build_faculty_db.py
    ```

## How to Run

1.  **Start the Ollama server** (if you haven't already) in a separate terminal:

    ```bash
    ollama serve
    ```

2.  **Start the Flask application:**

    ```bash
    python app.py
    ```

3.  Open your web browser and navigate to `http://127.0.0.1:5000`.
