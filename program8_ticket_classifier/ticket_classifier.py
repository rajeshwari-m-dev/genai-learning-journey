# Program 8: IT ticket classifier.
# It uses keywords first, and calls the LLM only when the keywords say "other".


from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Literal

from langchain_openai import ChatOpenAI

KEYWORDS = {
    "password": ["password", "login", "locked"],
    "network":  ["wifi", "internet", "vpn"],
    "software" :["teams", "crash", "application", "install"],
    "hardware": ["laptop", "screen", "keyboard"],
    
}

load_dotenv()
# Return a category by checking keywords. Returns "other" if none match.
def classify(text,keywords)->str:    
    
    for key,value in keywords.items():
        for val in value:
            if val in text.strip().lower():
                return key
   
    return "other"




class TicketInfo(BaseModel):
    category:Literal["network", "password","software", "hardware", "other"] =Field(
        description=(
            "Type of problem: "
            "network for internet or VPN, "
            "password for login or reset, "
            "software for apps and programs, "
            "hardware for devices, "
            "other if none fit."
        ))
    priority: Literal["low", "medium", "high"] = Field(
        description=(
            "high if the user cannot work or has a deadline. "
            "medium if the work is slow or partly broken. "
            "low for small, not urgent requests such as a new mouse or a set-up."
        )
    )
    reason: str = Field(
        description="One short sentence on why this category and priority were chosen."
    )


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
model = llm.with_structured_output(TicketInfo)



# Ask the LLM for category, priority and reason. Returns a TicketInfo.
def classify_llm(text):
    messages = [{"role":"system","content":"you are an IT support helper, classify the ticket"},
                {"role":"user","content":text}]
    
    
    result = model.invoke(
        input = messages
                
    )
    
    return result

usermessages = [
    "I forgot my password",
    "WiFi is very slow today",
    "My laptop screen is broken",
    "VPN not connecting",
    "Need a new mouse",
    "I can't get online since morning",
    "My screen keeps flickering and my boss needs a report in 1 hour",
    "Teams keeps crashing when I share my screen",
    "Excel freezes when I open a big file",
    "Outlook will not open since the last update",
    "Zoom has no sound in meetings",
    "My Photoshop licence has expired",
    "Chrome shows a blank white page",
    "Please set up Python for me on my machine"
]

if __name__ == "__main__":
    for msg in usermessages:
        result_keywords = classify(msg,KEYWORDS)
        print(f"[Keyword] {msg} --> {result_keywords}")
        if result_keywords == "other":
            result_llm = classify_llm(msg)
            print(f"[LLM] {msg} ---> {result_llm.category} | {result_llm.priority} | {result_llm.reason}")
            


    




