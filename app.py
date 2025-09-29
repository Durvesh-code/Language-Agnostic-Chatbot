# from flask import Flask, render_template, request, jsonify
# from chatbot import MultilingualChatbot   # chatbot class from chatbot.py

# app = Flask(__name__)

# # Initialize chatbot once
# chatbot = MultilingualChatbot()

# @app.route("/")
# def home():
#     return render_template("index.html")  # loads from templates/index.html

# @app.route("/ask", methods=["POST"])
# def ask():
#     data = request.get_json()
#     question = data.get("question", "").strip()

#     if not question:
#         return jsonify({"answer": "Please enter a valid question."})

#     # Get chatbot response
#     answer = chatbot.get_response(question)
#     return jsonify({"answer": answer})

# if __name__ == "__main__":
#     app.run(debug=True, port=5000)



# # app.py
# from flask import Flask, render_template, request, jsonify
# import time
# import threading

# app = Flask(__name__)

# # Initialize chatbot in a separate thread to prevent blocking
# chatbot = None
# chatbot_ready = False

# def initialize_chatbot():
#     global chatbot, chatbot_ready
#     try:
#         from chatbot import MultilingualChatbot
#         print("Starting chatbot initialization...")
#         chatbot = MultilingualChatbot()
#         chatbot_ready = True
#         print("Chatbot initialized successfully!")
#     except Exception as e:
#         print(f"Error initializing chatbot: {str(e)}")
#         chatbot_ready = False

# # Start initialization in background
# init_thread = threading.Thread(target=initialize_chatbot)
# init_thread.daemon = True
# init_thread.start()

# @app.route("/")
# def home():
#     return render_template("index.html")

# @app.route("/ask", methods=["POST"])
# def ask():
#     if not chatbot_ready:
#         return jsonify({"answer": "Chatbot is still initializing. Please try again in a moment."})
    
#     data = request.get_json()
#     question = data.get("question", "").strip()

#     if not question:
#         return jsonify({"answer": "Please enter a valid question."})

#     try:
#         # Get chatbot response with timeout
#         answer = chatbot.get_response(question)
#         return jsonify({"answer": answer})
#     except Exception as e:
#         return jsonify({"answer": f"Error processing your request: {str(e)}"})

# @app.route("/status")
# def status():
#     return jsonify({"status": "ready" if chatbot_ready else "initializing"})

# if __name__ == "__main__":
#     app.run(debug=True, port=5000, threaded=True)








# app.py (Updated to handle both RAG and Web Search)
# from flask import Flask, render_template, request, jsonify
# import threading
# from chatbot import MultilingualChatbot
# from web_search import get_web_search_answer # <-- IMPORT THE NEW FUNCTION
# import os
# app = Flask(__name__)

# # --- RAG Chatbot Initialization (remains the same) ---
# chatbot = None
# chatbot_ready = False

# def initialize_chatbot():
#     global chatbot, chatbot_ready
#     try:
#         print("Starting RAG chatbot initialization...")
#         chatbot = MultilingualChatbot()
#         chatbot_ready = True
#         print("RAG chatbot initialized successfully!")
#     except Exception as e:
#         print(f"Error initializing RAG chatbot: {str(e)}")

# init_thread = threading.Thread(target=initialize_chatbot)
# init_thread.daemon = True
# init_thread.start()

# # --- Flask Routes ---

# @app.route("/")
# def home():
#     return render_template("index.html")

# @app.route("/ask", methods=["POST"])
# def ask():
#     data = request.get_json()
#     question = data.get("question", "").strip()
#     use_web_search = data.get("use_web_search", False)
#     target_site = "svkmnmimsgu.ac.in"

#     if not question:
#         return jsonify({"answer": "Please enter a valid question."})

#     # Add debug logging
#     print(f"Received question: '{question}', Web Search: {use_web_search}")

#     if use_web_search:
#         try:
#             response_data = get_web_search_answer(question, target_site)
#             print(f"Web search response: {response_data}")
#             return jsonify(response_data)
#         except Exception as e:
#             print(f"Web search error: {e}")
#             return jsonify({"answer": f"Web search temporarily unavailable: {str(e)}", "images": []})
#     else:
#         if not chatbot_ready:
#             return jsonify({"answer": "The document chatbot is still initializing. Please wait."})
        
#         try:
#             answer = chatbot.get_response(question)
#             return jsonify({"answer": answer, "images": []})
#         except Exception as e:
#             return jsonify({"answer": f"Error with RAG chatbot: {str(e)}", "images": []})











# # app.py (Updated)
# from flask import Flask, render_template, request, jsonify
# import threading
# import os
# from chatbot import MultilingualChatbot
# from web_search import get_web_search_answer

# app = Flask(__name__)

# # --- RAG Chatbot Initialization ---
# chatbot = None
# chatbot_ready = False

# def initialize_chatbot():
#     global chatbot, chatbot_ready
#     try:
#         print("Starting RAG chatbot initialization...")
#         chatbot = MultilingualChatbot()
#         chatbot_ready = True
#         print("RAG chatbot initialized successfully!")
#     except Exception as e:
#         print(f"Error initializing RAG chatbot: {str(e)}")

# init_thread = threading.Thread(target=initialize_chatbot)
# init_thread.daemon = True
# init_thread.start()

# # --- Flask Routes ---

# @app.route("/")
# def home():
#     return render_template("index.html")

# @app.route("/ask", methods=["POST"])
# def ask():
#     data = request.get_json()
#     question = data.get("question", "").strip()
#     use_web_search = data.get("use_web_search", False)
#     target_site = "svkmnmimsgu.ac.in"

#     if not question:
#         return jsonify({"answer": "Please enter a valid question."})

#     print(f"📩 Question: '{question}', Web Search: {use_web_search}")

#     if use_web_search:
#         try:
#             response_data = get_web_search_answer(question, target_site)
#             print(f"✅ Web search completed")
#             return jsonify(response_data)
#         except Exception as e:
#             print(f"❌ Web search error: {e}")
#             return jsonify({
#                 "answer": f"Web search is currently unavailable. Error: {str(e)}", 
#                 "images": []
#             })
#     else:
#         if not chatbot_ready:
#             return jsonify({"answer": "The document chatbot is still initializing. Please wait."})
        
#         try:
#             answer = chatbot.get_response(question)
#             return jsonify({"answer": answer, "images": []})
#         except Exception as e:
#             return jsonify({"answer": f"Error with RAG chatbot: {str(e)}", "images": []})

# if __name__ == "__main__":
#     os.makedirs('static/scraped_images', exist_ok=True)
#     app.run(debug=True, port=5000)


# # app.py (Final Version)
# from flask import Flask, render_template, request, jsonify
# import threading
# import os
# from chatbot import MultilingualChatbot
# from web_search import get_web_search_answer

# app = Flask(__name__)

# # --- RAG Chatbot Initialization ---
# chatbot = None
# chatbot_ready = False

# def initialize_chatbot():
#     global chatbot, chatbot_ready
#     try:
#         print("Starting RAG chatbot initialization...")
#         chatbot = MultilingualChatbot()
#         chatbot_ready = True
#         print("RAG chatbot initialized successfully!")
#     except Exception as e:
#         print(f"Error initializing RAG chatbot: {str(e)}")

# init_thread = threading.Thread(target=initialize_chatbot)
# init_thread.daemon = True
# init_thread.start()

# # --- Flask Routes ---

# @app.route("/")
# def home():
#     return render_template("index.html")

# @app.route("/ask", methods=["POST"])
# def ask():
#     data = request.get_json()
#     question = data.get("question", "").strip()
#     use_web_search = data.get("use_web_search", False)
#     target_site = "svkmnmimsgu.ac.in"

#     if not question:
#         return jsonify({"answer": "Please enter a valid question."})

#     print(f"📩 Question: '{question}', Web Search: {use_web_search}")

#     if use_web_search:
#         if not chatbot_ready:
#              return jsonify({"answer": "The chatbot is still initializing. Please wait."})
#         try:
#             # --- MODIFIED LINE ---
#             # Pass the chatbot's local LLM to the web search function
#             response_data = get_web_search_answer(question, target_site, chatbot.llm)
#             # --- END MODIFICATION ---

#             print(f"✅ Web search completed")
#             return jsonify(response_data)
#         except Exception as e:
#             print(f"❌ Web search error: {e}")
#             return jsonify({
#                 "answer": f"Web search is currently unavailable. Error: {str(e)}", 
#                 "images": []
#             })
#     else:
#         if not chatbot_ready:
#             return jsonify({"answer": "The document chatbot is still initializing. Please wait."})
        
#         try:
#             answer = chatbot.get_response(question)
#             return jsonify({"answer": answer, "images": []})
#         except Exception as e:
#             return jsonify({"answer": f"Error with RAG chatbot: {str(e)}", "images": []})

# if __name__ == "__main__":
#     os.makedirs('static/scraped_images', exist_ok=True)
#     app.run(debug=True, port=5000)


# app.py (Final Version)
from flask import Flask, render_template, request, jsonify
import threading
import os
from chatbot import MultilingualChatbot
from web_search import get_web_search_answer

app = Flask(__name__)

# --- RAG Chatbot Initialization ---
chatbot = None
chatbot_ready = False

def initialize_chatbot():
    global chatbot, chatbot_ready
    try:
        print("Starting RAG chatbot initialization...")
        chatbot = MultilingualChatbot()
        chatbot_ready = True
        print("RAG chatbot initialized successfully!")
    except Exception as e:
        print(f"Error initializing RAG chatbot: {str(e)}")

init_thread = threading.Thread(target=initialize_chatbot)
init_thread.daemon = True
init_thread.start()

# --- Flask Routes ---

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "").strip()
    use_web_search = data.get("use_web_search", False)
    target_site = "svkmnmimsgu.ac.in"

    if not question:
        return jsonify({"answer": "Please enter a valid question."})

    print(f"📩 Question: '{question}', Web Search: {use_web_search}")

    if use_web_search:
        # No longer need to check if chatbot is ready for web search
        try:
            # --- MODIFIED LINE ---
            # Removed the chatbot.llm parameter
            response_data = get_web_search_answer(question, target_site)
            # --- END MODIFICATION ---

            print(f"✅ Web search completed")
            return jsonify(response_data)
        except Exception as e:
            print(f"❌ Web search error: {e}")
            return jsonify({
                "answer": f"Web search is currently unavailable. Error: {str(e)}", 
                "images": []
            })
    else:
        if not chatbot_ready:
            return jsonify({"answer": "The document chatbot is still initializing. Please wait."})
        
        try:
            answer = chatbot.get_response(question)
            return jsonify({"answer": answer, "images": []})
        except Exception as e:
            return jsonify({"answer": f"Error with RAG chatbot: {str(e)}", "images": []})

if __name__ == "__main__":
    os.makedirs('static/scraped_images', exist_ok=True)
    app.run(debug=True, port=5000)