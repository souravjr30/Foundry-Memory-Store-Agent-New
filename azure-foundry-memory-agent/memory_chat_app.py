import os
import time
import streamlit as st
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

# Page config
st.set_page_config(page_title="Memory-Enabled Chat", layout="wide")
st.title("🤖 Memory-Enabled Chat Agent")

# Initialize session state
if "client" not in st.session_state:
    st.session_state.client = AIProjectClient(
        endpoint=os.getenv("AZURE_EXISTING_AIPROJECT_ENDPOINT"),
        credential=DefaultAzureCredential()
    )

if "conversation" not in st.session_state:
    st.session_state.conversation = None

if "agent" not in st.session_state:
    st.session_state.agent = None

if "openai_client" not in st.session_state:
    st.session_state.openai_client = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

client = st.session_state.client

# Sidebar for configuration
st.sidebar.header("⚙️ Configuration")

# Memory Store Selection
st.sidebar.subheader("Memory Store")
memory_store_name = st.sidebar.text_input(
    "Memory Store Name",
    value="default-memory-store",
    help="Enter the name of the memory store to use"
)

if st.sidebar.button("Load/Create Memory Store"):
    with st.spinner("Loading memory store..."):
        stores = list(client.memory_stores.list())
        memory_store = None
        
        for store in stores:
            if store.name == memory_store_name:
                memory_store = store
                st.sidebar.success(f"✓ Using existing memory store: {memory_store.name}")
                break
        
        if memory_store is None:
            st.sidebar.info(f"Creating new memory store: {memory_store_name}")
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
                description="Memory store for chat agent",
                definition=definition,
            )
            st.sidebar.success(f"✓ Created memory store: {memory_store.name}")
        
        st.session_state.memory_store = memory_store
        st.session_state.memory_store_name = memory_store_name

# Agent Configuration
st.sidebar.subheader("Agent")
agent_name = st.sidebar.text_input(
    "Agent Name",
    value="chat-assistant",
    help="Name of the agent"
)

if st.sidebar.button("Initialize Agent"):
    with st.spinner("Initializing agent..."):
        if "memory_store" not in st.session_state:
            st.sidebar.error("Please load/create a memory store first!")
        else:
            memory_store = st.session_state.memory_store
            scope = "default-user"
            
            # Create memory search tool
            tool = MemorySearchTool(
                memory_store_name=memory_store.name,
                scope=scope,
                update_delay=0,
            )
            
            # Get or create agent
            try:
                agent = client.agents.get(agent_name=agent_name)
                st.sidebar.success(f"✓ Using existing agent: {agent.name}")
            except Exception:
                st.sidebar.info(f"Creating new agent: {agent_name}")
                agent = client.agents.create(
                    name=agent_name,
                    definition=PromptAgentDefinition(
                        model=os.getenv("MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"),
                        instructions="You are a helpful assistant that remembers customer preferences and context from previous conversations. Use the memory tool to recall past information.",
                        tools=[tool],
                    )
                )
                st.sidebar.success(f"✓ Created new agent: {agent.name}")
            
            st.session_state.agent = agent
            st.session_state.openai_client = client.get_openai_client()
            st.session_state.conversation = st.session_state.openai_client.conversations.create()
            st.session_state.chat_history = []

# Main Chat Interface
st.subheader("💬 Chat")

if st.session_state.agent is None:
    st.info("👈 Please configure the agent using the settings in the sidebar.")
else:
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.write(message["content"])
    
    # Chat input
    user_input = st.chat_input("Type your message here...")
    
    if user_input:
        # Display user message
        with st.chat_message("user"):
            st.write(user_input)
        
        # Add to history
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        
        # Get agent response
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.openai_client.responses.create(
                    input=user_input,
                    conversation=st.session_state.conversation.id,
                    extra_body={"agent": {"name": st.session_state.agent.name, "type": "agent_reference"}},
                )
                
                assistant_response = response.output_text
                
                # Display assistant message
                with st.chat_message("assistant"):
                    st.write(assistant_response)
                
                # Add to history
                st.session_state.chat_history.append({"role": "assistant", "content": assistant_response})
                
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    # Sidebar info
    st.sidebar.subheader("📊 Session Info")
    if st.session_state.agent:
        st.sidebar.write(f"**Agent:** {st.session_state.agent.name}")
    if "memory_store" in st.session_state:
        st.sidebar.write(f"**Memory Store:** {st.session_state.memory_store.name}")
    if st.session_state.conversation:
        st.sidebar.write(f"**Conversation ID:** {st.session_state.conversation.id}")
    st.sidebar.write(f"**Messages:** {len(st.session_state.chat_history)}")
    
    # Clear chat button
    if st.sidebar.button("🗑️ Clear Chat History"):
        st.session_state.chat_history = []
        st.session_state.conversation = st.session_state.openai_client.conversations.create()
        st.rerun()
