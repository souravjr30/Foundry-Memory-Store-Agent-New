# Foundry-Memory-Store-Agent
# Azure Foundry Memory Agent

This repository contains the setup and validation steps for running the **Azure Foundry Memory Agent** locally using VS Code and Python.

---

## Prerequisites

Before getting started, ensure the following requirements are met:

### 1. Azure Foundry Setup

* An Azure subscription. Create one for free - https://azure.microsoft.com/pricing/purchase-options/azure-account?cid=msft_learn
* A Microsoft Foundry project with authorization and permissions configured - https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/create-projects?view=foundry&tabs=foundry
* A **Chat Model** is deployed in the project - https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-models/how-to/create-model-deployments?view=foundry
  *Example:* `gpt-4o`
* An **Embedding Model** is deployed in the project - https://learn.microsoft.com/en-us/azure/ai-foundry/openai/tutorials/embeddings?view=foundry
  *Example:* `text-embedding-3-small`
* Python 3.8 or later with a configured environment or REST API access.

### 2. Required Azure Role (Very Important ⚠️)

The user **must** have the **Azure AI User** role assigned to the Foundry Service.

#### Steps to assign the role:

1. Log in to your Azure account.
2. Navigate to your **Foundry Service**.
3. Click **Go to Foundry Portal**.
4. Click your profile picture (top-right corner).
5. Select **Project Details**.
6. Under **View Resource**, click **Manage this resource in the Azure Portal**.
7. Open **Access Control (IAM)**.
8. Add a new role assignment:

   * Role: **Azure AI User**
   * Scope: Foundry Project
9. Ensure your user account has this role assigned.

---

## Local Setup Instructions

### Step 0: Clone the Repository

1. Open **VS Code**.
2. Open a new folder (name it anything you like, e.g. `ms-foundry-memory-agent`).
3. Clone the repository:

   ```bash
   git clone https://github.com/Python3-Pyro/azure-foundry-memory-agent.git
   ```

---

### Step 1: Create a Python Virtual Environment

1. In VS Code, press **Ctrl + Shift + P**
2. Select **Python: Create Environment**
3. This will automatically install all dependencies listed in `requirements.txt`.

---

### Step 2: Verify Dependencies

1. Open a new terminal in VS Code.
2. Select **Git Bash** as the terminal.
3. Verify installed dependencies:

   ```bash
   pip list
   ```

---

### Step 3: Configure Environment Variables

1. Rename the file:

   ```text
   sample.env → .env
   ```
2. Update `.env` with values from your Foundry Project:

   ```env
   AZURE_EXISTING_AIPROJECT_ENDPOINT=
   MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME=
   MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME=
   ```

---

### Step 4: Confirm Working Directory

Ensure you are in the correct project directory:

```bash
pwd
```

This should display the path where the Git repository was cloned.

---

### Step 5: Validate Authentication

Run the authentication test:

```bash
python auth_test.py
```

#### Expected Output:

```text
🧪 Testing auth by listing memory stores...
<iterator object azure.core.paging.ItemPaged at 0xXXXXXXXXXXXX>
✔ Authentication successful
```

#### Troubleshooting

If authentication fails:

* Ensure you are logged into Azure:

  ```bash
  az login
  ```
* Re-check that your user has the **Azure AI User** role (see Prerequisites → Required Azure Role).

---

## Notes

* This project assumes familiarity with Azure, Python virtual environments, and VS Code.
* Always ensure your Azure permissions are correctly configured before running the application.

---
