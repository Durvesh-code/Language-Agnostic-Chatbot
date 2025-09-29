# Enhanced Multilingual Chatbot for SIH
import os
import json
import logging
from datetime import datetime
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.prompts import PromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain.memory import ConversationSummaryBufferMemory
from langchain.schema.runnable import RunnablePassthrough

# new imports
from langchain_ollama import OllamaLLM
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

#

# chatbot.py (partial improvements)
# Add these imports at the top
import time
from functools import lru_cache

# Modify the get_response method to include timeout
def get_response(self, question, timeout=30):
    """Get response from the chatbot with timeout"""
    try:
        start_time = time.time()
        
        # Simple implementation without threads for now
        response = self.rag_chain.invoke({"question": question})
        
        # Check if we've exceeded timeout
        if time.time() - start_time > timeout:
            return "Request timed out. Please try a simpler question."
            
        self.memory.save_context({"question": question}, {"output": response})
        return response
    except Exception as e:
        error_msg = f"I encountered an error: {str(e)}. Please try again or rephrase your question."
        logging.error(f"Error processing question: {question}. Error: {str(e)}")
        return error_msg
    

#



# ---------- Logging Setup ----------
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, f'chatbot_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'),
    level=logging.INFO,
    format='{"time": "%(asctime)s", "user": "%(name)s", "message": "%(message)s"}'
)


class MultilingualChatbot:
    def __init__(self):
        # Initialize with llama3:8b
        self.llm = OllamaLLM(model="llama3:8b")

        # Use a smaller embedding model for your hardware
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.CHROMA_DB_PATH = "./chroma_db"
        self.DOCS_DIR = "./docs"  # Directory containing all PDFs

        # Initialize vector store
        self.vector_store = self.setup_vector_store()
        self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})

        # Enhanced memory that summarizes past conversations
        self.memory = ConversationSummaryBufferMemory(
            llm=self.llm,
            max_token_limit=1000,
            memory_key="chat_history",
            return_messages=True,
            input_key="question"
        )

        # Prompt with multilingual support
        self.prompt = PromptTemplate(
            template="""
                You are SVKM Bot, a helpful and professional multilingual AI assistant for SVKM's Institute of Technology, Dhule.
                You answer questions in the same language the question was asked.

                Context from institutional documents:
                {context}

                Conversation history:
                {chat_history}

                Question: {question}

                Guidelines:
                1. Your name is SVKM Bot.
                2. If you don't know the answer from the context, politely say so.
                3. Suggest contacting the administration office for more information if needed.
                4. Do not provide answers that are not supported by the context from the documents.

                Answer: 
                """,
            input_variables=["context", "chat_history", "question"]
        )
        # Setup the RAG chain
        self.rag_chain = (
            {
                "context": lambda x: self.format_docs(self.retriever.invoke(x["question"])),
                "question": RunnablePassthrough(),
                "chat_history": lambda x: self.memory.load_memory_variables({})["chat_history"]
            }
            | self.prompt
            | self.llm
            | StrOutputParser()
        )

    def setup_vector_store(self):
        """Create or load vector store from documents in the ./docs folder"""
        if not os.path.exists(self.CHROMA_DB_PATH):
            print(f"Creating new vector store from all PDFs in '{self.DOCS_DIR}' directory...")
            
            # Ensure the docs directory exists
            os.makedirs(self.DOCS_DIR, exist_ok=True)

            # Load all PDFs from the specified directory
            loader = DirectoryLoader(self.DOCS_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader, show_progress=True)
            documents = loader.load()

            if not documents:
                raise ValueError(f"No PDF documents found in the '{self.DOCS_DIR}' directory. Please add your PDF files to that folder and try again.")

            # Split documents
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            chunks = text_splitter.split_documents(documents)

            # Create vector store
            vector_store = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=self.CHROMA_DB_PATH
            )
            print(f"Vector store created with {len(chunks)} chunks from {len(documents)} documents.")
        else:
            print(f"Loading existing vector store from '{self.CHROMA_DB_PATH}'...")
            vector_store = Chroma(
                persist_directory=self.CHROMA_DB_PATH,
                embedding_function=self.embeddings
            )
            print("Vector store loaded.")

        return vector_store

    def format_docs(self, docs):
        """Format documents for context"""
        return "\n\n".join(doc.page_content for doc in docs)

    def get_response(self, question):
        """Get response from the chatbot"""
        try:
            response = self.rag_chain.invoke({"question": question})
            self.memory.save_context({"question": question}, {"output": response})
            return response
        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}. Please try again or rephrase your question."
            logging.error(f"Error processing question: {question}. Error: {str(e)}")
            return error_msg

    def chat_loop(self):
        """Main chat loop"""
        print("Multilingual Chatbot for SVKM's Institute of Technology, Dhule")
        print("Using llama3:8b model")
        print("Type 'exit' to end the conversation.\n")

        while True:
            try:
                user_input = input("You: ").strip()

                if user_input.lower() == 'exit':
                    print("Bot: Goodbye! Have a great day.")
                    break

                if not user_input:
                    continue

                response = self.get_response(user_input)
                print(f"Bot: {response}")

                # Log conversation
                log_entry = {
                    "question": user_input,
                    "response": response,
                    "timestamp": datetime.now().isoformat()
                }
                logging.info(json.dumps(log_entry))

            except KeyboardInterrupt:
                print("\nBot: Session ended by user. Goodbye!")
                break
            except Exception as e:
                print(f"Bot: I encountered an unexpected error. Please try again.")
                logging.error(f"Unexpected error: {str(e)}")


# Initialize and run the chatbot
if __name__ == "__main__":
    chatbot = MultilingualChatbot()
    chatbot.chat_loop()