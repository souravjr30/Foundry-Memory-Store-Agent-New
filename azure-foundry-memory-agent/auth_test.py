import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.core.credentials import AzureKeyCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

endpoint = os.getenv("AZURE_EXISTING_AIPROJECT_ENDPOINT")
api_key = os.getenv("AZURE_API_KEY")

if not endpoint:
    raise ValueError("❌ AZURE_EXISTING_AIPROJECT_ENDPOINT is missing")

# Prefer Entra token auth if available, else API key
if api_key:
    print("🔑 Using API key authentication")
    credential = AzureKeyCredential(api_key)
else:
    print("☁ Using DefaultAzureCredential (Azure CLI / Managed Identity)")
    credential = DefaultAzureCredential()

project_client = AIProjectClient(endpoint=endpoint, credential=credential)

# Test authentication
try:
    print("🧪 Testing auth by listing memory stores...")
    print(project_client.memory_stores.list())
    print("✔ Authentication successful")
except Exception as e:
    raise RuntimeError("❌ Authentication test failed — your credentials cannot access this AI Project") from e
