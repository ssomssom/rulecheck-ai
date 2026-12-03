import os 
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv() # Reads the api key
# loads .env and creates OpenAI client
# Loads the OpenAi api client key
# The embedding model converts text -> embedding vectors (numbers that capture meaning)
# So it can refer back even if question is using different wordings (part of vector search functionality)
# Understanding = embeddings

# Finding = vector search.
def make_client():
    # Public OpenAI path
    # Uses gpt 4o mini model
    # text-embeddding... stores the meaning behind the words and stuff so it can relay and use the content even when you are using different wordings when talking to LLM (Vector search)
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY")), "gpt-4o-mini", "text-embedding-3-small"

client, chat_model, embed_model = make_client()

# Also part of embedding i.e understanding the meaning behind the stuff it is fed.
def embed_texts(texts: list[str]) -> list[list[float]]:
    clean = [t for t in texts if isinstance(t, str) and t.strip()]
    if not clean:
        raise ValueError("embed_texts received no non-empty strings")
    resp = client.embeddings.create(model=embed_model, input=clean)
    return [d.embedding for d in resp.data]
