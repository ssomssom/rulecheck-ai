from openai import OpenAI
from dotenv import load_dotenv #reads any env file where our api key is stored

#to load the env file where api key is stored
load_dotenv()
client = OpenAI()

resp = client.responses.create(
    model="gpt-4o-mini",
    input="say hello"

)

print(resp.output_text)
