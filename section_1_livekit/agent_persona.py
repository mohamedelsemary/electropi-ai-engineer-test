from livekit.agents import Agent
from section_1_livekit.tools import get_order_status, cancel_order  
from section_1_livekit.system_prompt import FOOD_DELIVERY_SYSTEM_PROMPT

class SupportAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=FOOD_DELIVERY_SYSTEM_PROMPT,
            tools=[get_order_status, cancel_order], 
        )