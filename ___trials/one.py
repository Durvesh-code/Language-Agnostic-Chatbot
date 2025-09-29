# Enhanced Multilingual Chatbot for SIH
import os
import json
import logging
from datetime import datetime
from langchain_community.llms import Ollama
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.prompts import PromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain.memory import ConversationSummaryBufferMemory
from langchain.schema.runnable import RunnablePassthrough

# Set up logging
logging.basicConfig(
    filename=f'chatbot_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json',
    level=logging.INFO,
    format='{"time": "%(asctime)s", "user": "%(name)s", "message": "%(message)s"}'
)

class MultilingualChatbot:
    def __init__(self):
        # Initialize with codellama:13b as requested
        self.llm = Ollama(model="codellama:13b")
        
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
        
        # Improved prompt template with multilingual support
        self.prompt = PromptTemplate(
            template="""
            You are a helpful multilingual assistant for SVKM's Institute of Technology, Dhule.
            You answer questions in the same language the question was asked.
            
            Context from institutional documents:
            {context}
            
            Conversation history:
            {chat_history}
            
            Question: {question}
            
            Guidelines:
            1. Answer in the same language as the question
            2. If you don't know the answer from the context, politely say so
            3. Suggest contacting the administration office for more information if needed
            4. Be helpful and professional
            
            Answer: 
            """,
            input_variables=["context", "chat_history", "question"]
        )
        
        # Setup the chain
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
        """Create or load vector store from documents"""
        if not os.path.exists(self.CHROMA_DB_PATH):
            print("Creating new vector store from documents...")
            os.makedirs(self.DOCS_DIR, exist_ok=True)
            
            # Load all PDFs from directory
            loader = DirectoryLoader(self.DOCS_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader)
            documents = loader.load()
            
            if not documents:
                # Fallback to single PDF if directory is empty
                print("No documents found in docs directory, trying single PDF...")
                loader = PyPDFLoader("An_Institutional_Analysis_of_SVKM.pdf")
                documents = loader.load()
            
            if not documents:
                raise ValueError("No PDF documents found. Please add your PDF files.")
            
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
            print("Loading existing vector store...")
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
            # Get response from the chain
            response = self.rag_chain.invoke({"question": question})
            
            # Save to memory
            self.memory.save_context({"question": question}, {"output": response})
            
            return response
        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}. Please try again or rephrase your question."
            logging.error(f"Error processing question: {question}. Error: {str(e)}")
            return error_msg
    
    def chat_loop(self):
        """Main chat loop"""
        print("Multilingual Chatbot for SVKM's Institute of Technology, Dhule")
        print("Using codellama:13b model")
        print("Type 'exit' to end the conversation.\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() == 'exit':
                    print("Bot: Goodbye! Have a great day.")
                    break
                
                if not user_input:
                    continue
                
                # Get response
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