import os
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    MemoryStoreDefaultDefinition, 
    MemoryStoreDefaultOptions,
    MemorySearchTool,
    PromptAgentDefinition,
)
from azure.identity import DefaultAzureCredential

load_dotenv()

# Initialize the client
client = AIProjectClient(
    endpoint=os.getenv("AZURE_EXISTING_AIPROJECT_ENDPOINT"),
    credential=DefaultAzureCredential()
)

# Set scope to associate the memories with
# You can also use "{{$userId}}" to take the oid of the request authentication header
scope = "user"

# List all memory stores and select the first one
stores_list = client.memory_stores.list()
stores = list(stores_list)

if not stores:
    print("No memory stores found. Creating one...")
    definition = MemoryStoreDefaultDefinition(
        chat_model=os.getenv("MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"),
        embedding_model=os.getenv("MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME"),
        options=MemoryStoreDefaultOptions(
            user_profile_enabled=True, 
            chat_summary_enabled=True
        ),
    )
    memory_store = client.memory_stores.create(
        name="demo_memory_store",
        description="Memory store for agent",
        definition=definition,
    )
    print(f"Created memory store: {memory_store.name}")
else:
    memory_store = stores[0]
    print(f"Using memory store: {memory_store.name}")

# Create memory search tool
tool = MemorySearchTool(
    memory_store_name=memory_store.name,
    scope=scope,
    update_delay=1,  # Wait 1 second of inactivity before updating memories
    # In a real application, set this to a higher value like 300 (5 minutes, default)
)

# Create a prompt agent with memory search tool
agent = client.agents.create_version(
    agent_name="DemoAgent",
    definition=PromptAgentDefinition(
        model=os.getenv("MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"),
        instructions="You are a helpful assistant that answers general questions",
        tools=[tool],
    )
)

print(f"Agent created (id: {agent.id}, name: {agent.name}, version: {agent.version})")