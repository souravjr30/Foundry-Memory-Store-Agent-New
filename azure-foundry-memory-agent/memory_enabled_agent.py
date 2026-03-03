import os
import time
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

# Get memory store name from user
memory_store_name = input("Enter memory store name (or press Enter to use 'default-memory-store'): ").strip()
if not memory_store_name:
    memory_store_name = "default-memory-store"

# Get or create a memory store
stores = list(client.memory_stores.list())
memory_store = None

# Check if the requested memory store exists
for store in stores:
    if store.name == memory_store_name:
        memory_store = store
        print(f"Using existing memory store: {memory_store.name}")
        break

# If not found, create a new one
if memory_store is None:
    print(f"Memory store '{memory_store_name}' not found. Creating new one...")
    definition = MemoryStoreDefaultDefinition(
        chat_model=os.getenv("MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"),
        embedding_model=os.getenv("MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME"),
        options=MemoryStoreDefaultOptions(
            user_profile_enabled=True, 
            chat_summary_enabled=True
        ),
    )
    memory_store = client.memory_stores.create(
        name=memory_store_name,
        description=f"Memory store created for agent",
        definition=definition,
    )
    print(f"Created memory store: {memory_store.name}")

# Create memory search tool
scope = "defaultUser"
tool = MemorySearchTool(
    memory_store_name=memory_store.name,
    scope=scope,
    update_delay=0,
)

# Get or create agent with memory tool
agent_name = "demo-memory-assistant"
try:
    # Try to get existing agent
    agent = client.agents.get(agent_name=agent_name)
    print(f"Using existing agent: {agent.name}")
except Exception:
    # Create new agent if it doesn't exist
    agent = client.agents.create(
        name=agent_name,
        definition=PromptAgentDefinition(
            model=os.getenv("MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"),
            instructions="You are a helpful coffee shop assistant that remembers customer preferences. Use the memory tool to recall past orders and preferences.",
            tools=[tool],
        )
    )
    print(f"Created new agent: {agent.name}")

# Get OpenAI client for conversations
openai_client = client.get_openai_client()

# Create a conversation with the agent with memory tool enabled
conversation = openai_client.conversations.create()
print(f"Created conversation (id: {conversation.id})")

# Create an agent response to initial user message
response = openai_client.responses.create(
    input="I prefer dark roast coffee",
    conversation=conversation.id,
    extra_body={"agent": {"name": agent.name, "type": "agent_reference"}},
)

print(f"Response output: {response.output_text}")

# After an inactivity in the conversation, memories will be extracted from the conversation and stored
print("Waiting for memories to be stored...")
time.sleep(10) # Wait for memory update delay to pass

# Create a new conversation
new_conversation = openai_client.conversations.create()
print(f"Created new conversation (id: {new_conversation.id})")

# Create an agent response with stored memories
new_response = openai_client.responses.create(
    input="Please order my usual coffee",
    conversation=new_conversation.id,
    extra_body={"agent": {"name": agent.name, "type": "agent_reference"}},
)

print(f"Response output: {new_response.output_text}")