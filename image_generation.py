import os
from openai import OpenAI
from dotenv import load_dotenv
import base64

load_dotenv()

api_key = os.getenv("FOUNDRY_KEY")
endpoint = os.getenv("ENDPOINT")
model_name = os.getenv("MODEL_NAME")

client = OpenAI(api_key=api_key, base_url=endpoint)

prompt = "Generate an image of a futuristic city skyline at sunset."

result = client.reponses.create(
    model=model_name,
    input=prompt,
    tools=[{"type": "image_generation", "name": "image_generation"}]
)

image_base64 = next((item for item in result.output if item["type"] == "image"), None)["image_base64"]

with open("foundry_generated.png", "wb") as f:
    f.write(base64.b64decode(image_base64))

print("Saved: foundry_generated.png")