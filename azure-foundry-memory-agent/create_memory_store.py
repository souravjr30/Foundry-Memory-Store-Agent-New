import os
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MemoryStoreDefaultDefinition, MemoryStoreDefaultOptions
from azure.identity import DefaultAzureCredential

load_dotenv()

# Initialize the client
client = AIProjectClient(
    endpoint=os.getenv("AZURE_EXISTING_AIPROJECT_ENDPOINT"),
    credential=DefaultAzureCredential()
)


# Specify memory store options
options = MemoryStoreDefaultOptions(
    chat_summary_enabled=True,
    user_profile_enabled=True,
    user_profile_details="Avoid irrelevant or sensitive data, such as age, financials, precise location, and credentials"
)

# Create memory store
definition = MemoryStoreDefaultDefinition(
    chat_model=os.getenv("MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"),  # Your chat model deployment name
    embedding_model=os.getenv("MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME"),  # Your embedding model deployment name
    options=options
)

memory_store = client.memory_stores.create(
    name="demo_memory_store",
    definition=definition,
    description="Memory store for customer support agent",
)

print(f"Created memory store: {memory_store.name}")