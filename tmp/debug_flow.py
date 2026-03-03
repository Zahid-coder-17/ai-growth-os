import asyncio
import json
import uuid
import httpx

BASE_URL = "http://127.0.0.1:8000"

async def debug():
    email = f"debug_{uuid.uuid4().hex[:6]}@example.com"
    password = "password123"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print(f"--- Registering {email} ---")
        try:
            r = await client.post(f"{BASE_URL}/api/v1/auth/register", json={
                "email": email,
                "password": password
            })
            print(f"Registration: {r.status_code}")
            if r.status_code != 201:
                print(r.text)
                return
        except Exception as e:
            print(f"Registration failed: {e}")
            return

        print("--- Logging in ---")
        r = await client.post(f"{BASE_URL}/api/v1/auth/login", json={
            "email": email,
            "password": password
        })
        print(f"Login: {r.status_code}")
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        print("--- Creating Workspace ---")
        r = await client.post(f"{BASE_URL}/api/v1/workspaces", headers=headers, json={
            "name": "Debug WS",
            "emoji": "🛠"
        })
        print(f"Workspace: {r.status_code}")
        ws_id = r.json()["id"]

        print("--- Creating Project ---")
        r = await client.post(f"{BASE_URL}/api/v1/workspaces/{ws_id}/projects", headers=headers, json={
            "name": "Debug Proj",
            "business_idea": "An AI that debugs other AI systems.",
            "target_audience": "Developers",
            "revenue_goal": 10000,
            "emoji": "🔍"
        })
        print(f"Project Create: {r.status_code}")
        if r.status_code != 201:
            print(f"ERROR BODY: {r.text}")
        else:
            print("Project created successfully!")

if __name__ == "__main__":
    asyncio.run(debug())
