import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("FOUNDRY_KEY")
endpoint = os.getenv("ENDPOINT")
model_name = os.getenv("MODEL_NAME")

image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/6/62/Eiffel_Tower_from_the_Trocadero%2C_Paris_5_February_2014.jpg/800px-Eiffel_Tower_from_the_Trocadero%2C_Paris_5_February_2014.jpg"

client = OpenAI(api_key=api_key, base_url=endpoint)

result = client.responses.create(
    model=model_name,
    input=[
        {
            "role": "user",
            "content": [
                {"type": "input_text", "text": "What is the capital of France?"},
                {"type": "input_image", "image_url": image_url}
            ]
        }
    ]
)

print(result.output_text)