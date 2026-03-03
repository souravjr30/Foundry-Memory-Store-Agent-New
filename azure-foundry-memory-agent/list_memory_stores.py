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

# List all memory stores
stores_list = client.memory_stores.list()

# Convert iterator to list and print
stores = list(stores_list)
print(f"Found {len(stores)} memory stores:")
for store in stores:
    print(f"- Name: {store.name}")
    print(f"  ID: {store.id}")
    print(f"  Description: {store.description}")
    if hasattr(store, 'definition') and store.definition:
        print(f"  Definition: {store.definition}")
    print()