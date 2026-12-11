
import os
from dotenv import load_dotenv
from adaption import Adaption

load_dotenv()

client = Adaption(
    api_key=os.getenv("ADAPTION_API_KEY")
)

print("\nChecking Adaption API...")

# Fetch models available to your API key
models = client.models.list(type="hosted")

print("\nAvailable models:")
for model in models.data:
    print("-", model.id)

# Test actual LLM inference
response = client.responses.create(
    model="qwen3.5-397b",
    input="You are IncidentPilot AI. Explain how you would investigate a payment API returning HTTP 500 errors. Give three investigation steps."
)

print("\nLLM RESPONSE:")
print(response.output_text)
