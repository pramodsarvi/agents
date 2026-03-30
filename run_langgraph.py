from dotenv import load_dotenv
import os
import sys
from langchain_core.messages import HumanMessage

# Load env BEFORE imports that might init LLMs
load_dotenv()

# Check for dummy key
if os.getenv("OPENAI_API_KEY", "").startswith("sk-dummy"):
    print("⚠️  WARNING: You are using a dummy OpenAI API key.")
    print("   Please edit .env to add your real key for this to work.")
    # We continue, but it will likely fail at the LLM step

from langgraph_agent.graph import create_agent_graph
import time

def main():
    print("🚀 Initializing LangGraph Agent (Session Mode)...")
    app = create_agent_graph()
    
    # Session Configuration
    # Session Configuration
    default_session = "user_session_001"
    session_id = input(f"🆔 Enter Session ID (default: {default_session}): ").strip() or default_session
    config = {"configurable": {"thread_id": session_id}}
    
    print(f"🆔 Session ID: {session_id}")
    print("💬 Type 'exit' to quit.\n")
    
    while True:
        try:
            user_input = input("👤 User: ")
            if user_input.lower() in ["exit", "quit", "q"]:
                print("👋 session ended.")
                break
                
            start = time.time()
            
            # State Input: We pass 'messages' list
            # LangGraph checkpointer will merge this with history
            input_state = {
                "messages": [HumanMessage(content=user_input)],
                "question": user_input, # Legacy field for compatibility
                "steps_history": []
            }
            
            print("🌊 Agent: ", end="", flush=True)
            
            final_output = None
            for event in app.stream(input_state, config=config):
                for node, update in event.items():
                    # print(f".", end="", flush=True) # Minimal progress indicator
                    if node == "response":
                        final_output = update
            
            end = time.time()
            
            if final_output:
                print(f"\n{final_output.get('final_response')}")
            else:
                print("\n(No response generated)")
            
            print(f"\n[⏱️ {end - start:.2f}s | Thread: {session_id}]")
            print("-" * 50)

        except KeyboardInterrupt:
            print("\n👋 Exiting...")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
