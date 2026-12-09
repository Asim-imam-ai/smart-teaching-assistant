import re

def classify_intent(message: str) -> str:
    text = message.strip().casefold()
    if re.search(r"\b(mcqs?|quiz|test|assessment|practice questions)\b", text):
        return "assessment"
    if re.search(r"\b(study plan|revision plan|progress|weak topics)\b", text):
        return "learning"
    return "tutor"
