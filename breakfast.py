
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

# Load API key from .env file
load_dotenv()

# Connect to Anthropic
llm = ChatAnthropic(
    model="claude-haiku-4-5-20251001",
    temperature=0.7
)

# Ask for exactly five healthy breakfast ideas
prompt = """
Give exactly 5 healthy vegetarian breakfast ideas.

Healthy means:
- Include whole grains or other nutritious carbohydrates.
- Include protein.
- Include vegetables or fruits where suitable.
- Use minimal added sugar and excess oil.
- Prefer simple, affordable meals.

Format:
- Number the ideas from 1 to 5.
- Write each idea on one line.
- Do not add an introduction or conclusion.
"""

# Send prompt to the AI
reply = llm.invoke(prompt)

# Print the complete response object
print("COMPLETE RESPONSE:")
print(reply)

# Print only the text
print("\nBREAKFAST IDEAS:")
print(reply.content)



