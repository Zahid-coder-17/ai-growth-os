
import requests
import json
import uuid

BASE_URL = "http://localhost:8000/api/v1"
EMAIL = f"tester_{uuid.uuid4().hex[:8]}@example.com"
PASSWORD = "password123"
NAME = "Zahid Tester"

def test_flow():
    print(f"--- Starting Test Flow for {EMAIL} ---")
    
    # 1. Register
    print("\n[1] Registering...")
    resp = requests.post(f"{BASE_URL}/auth/register", json={
        "email": EMAIL,
        "password": PASSWORD,
        "name": NAME
    })
    if resp.status_code != 201 and resp.status_code != 200:
        print(f"FAILED: {resp.text}")
        return
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("SUCCESS: Registered and got token.")

    # 2. Create Workspace
    print("\n[2] Creating Workspace...")
    resp = requests.post(f"{BASE_URL}/workspaces", headers=headers, json={
        "name": "Test Workspace",
        "description": "A workspace for testing",
        "emoji": "🛠️"
    })
    if resp.status_code != 201:
        print(f"FAILED: {resp.text}")
        return
    workspace_id = resp.json()["id"]
    print(f"SUCCESS: Created Workspace ID: {workspace_id}")

    # 2.5 List Workspaces
    print("\n[2.5] Listing Workspaces...")
    resp = requests.get(f"{BASE_URL}/workspaces", headers=headers)
    if resp.status_code != 200:
        print(f"FAILED: {resp.text}")
        return
    print(f"SUCCESS: Found {len(resp.json())} workspaces.")

    # 3. Create Project
    print("\n[3] Creating Project...")
    resp = requests.post(f"{BASE_URL}/workspaces/{workspace_id}/projects", headers=headers, json={
        "name": "Dental AI Project",
        "business_idea": "An AI agent for booking dental appointments",
        "target_audience": "Dentists in USA",
        "niche": "Healthcare IT",
        "pricing": "$99/mo",
        "revenue_goal": 5000,
        "emoji": "🦷"
    })
    if resp.status_code != 201:
        print(f"FAILED: {resp.text}")
        return
    project_id = resp.json()["id"]
    print(f"SUCCESS: Created Project ID: {project_id}")

    # 4. Chat Test
    print("\n[4] Sending Chat Message...")
    resp = requests.post(f"{BASE_URL}/projects/{project_id}/chat", headers=headers, json={
        "message": "Who are my top competitors for this dental idea?"
    })
    if resp.status_code != 200:
        print(f"FAILED: {resp.text}")
        return
    chat_resp = resp.json()
    print(f"SUCCESS: AI Response: {chat_resp['content'][:200]}...")
    if chat_resp.get("tool_calls"):
        print(f"TOOLS CALLED: {[tc['tool'] for tc in chat_resp['tool_calls']]}")

    print("\n--- TEST FLOW COMPLETE: ALL SYSTEMS NOMINAL ---")

if __name__ == "__main__":
    test_flow()
