import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv


sys.path.append(str(Path(__file__).parent.parent))


from livekit.agents import AgentSession
from livekit.agents.voice.run_result import (
    ChatMessageEvent,
    FunctionCallEvent,
    FunctionCallOutputEvent,
)


from section_1_livekit.config import build_llm
from section_1_livekit.agent_persona import SupportAgent

load_dotenv()

async def get_user_input():
    
    return await asyncio.to_thread(input, "\n [You]: ")

def handle_agent_events(event):
    if isinstance(event, ChatMessageEvent):
        
        if event.item.role == "assistant":
            print(f" [Agent]: {event.item.text_content}")
    elif isinstance(event, FunctionCallEvent):
        print(f"  [System Notice]: LLM decided to call tool '{event.item.name}' with args: {event.item.arguments}")
    elif isinstance(event, FunctionCallOutputEvent):
        print(f"  [System Notice]: Tool execution finished. Result: {event.item.output}")

async def main() -> None:
    print("============================================================")
    print("  Welcome to the LiveKit Agent Assistant!        ")
    print("   (Type 'exit' or 'quit' anytime to end the chat session)  ")
    print("============================================================")

    
    session = AgentSession(llm=build_llm())
    await session.start(SupportAgent()) 
    waiting_for_final_timeout = False

    print("⏳ [Agent is initializing and preparing greeting]...")
    greeting_result = await session.run(user_input="Hello! Start the conversation by introducing yourself and welcoming the customer.")
    for event in greeting_result.events:
        handle_agent_events(event)

    
    while True:
        try:
            current_timeout = 10.0 if waiting_for_final_timeout else 3600.0
            
            try:
                user_text = await asyncio.wait_for(get_user_input(), timeout=current_timeout)
            except asyncio.TimeoutError:
          
                print("\n  [System Notice]: Inactivity detected after sign-off words (10 seconds timeout).")
                print(" [Agent is signing off]...")
                bye_result = await session.run(user_input="The user has been silent after closing words. Say a final polite goodbye.")
                for event in bye_result.events:
                    handle_agent_events(event)
                break

            clean_input = user_text.strip().lower()

            if clean_input in ["exit", "quit"]:
                print(" Goodbye! End of session.")
                break
            
            if not user_text.strip():
                continue

            closing_keywords = ["thank you", "thanks", "bye", "goodbye"]
            if any(keyword in clean_input for keyword in closing_keywords):
                waiting_for_final_timeout = True
            else:
                waiting_for_final_timeout = False

            result = await session.run(user_input=user_text)
            for event in result.events:
                handle_agent_events(event)

        except Exception as e:
            print(f" An error occurred: {e}")

    await session.aclose()

if __name__ == "__main__":
    asyncio.run(main())