import asyncio
import httpx
from httpx import AsyncClient

async def test():
    async with AsyncClient(base_url="http://localhost:8000") as client:
        # 1. Register
        user_data = {
            "email": "test_loop@example.com",
            "password": "password123",
            "name": "Test User"
        }
        res = await client.post("/api/v1/auth/register", json=user_data)
        
        # 2. Login
        res = await client.post("/api/v1/auth/login", json={"email": "test_loop@example.com", "password": "password123"})
        if res.status_code != 200:
            print("Login failed:", res.status_code, res.text)
            return
        
        token = res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 3. Create Workspace
        res = await client.post("/api/v1/workspaces", json={"name": "Test WS", "description": "Test", "emoji": "🚀"}, headers=headers)
        ws_id = res.json()["id"]
        
        # 4. Create Project
        res = await client.post(f"/api/v1/workspaces/{ws_id}/projects", json={
            "name": "Test Project",
            "business_idea": "An AI that writes code",
            "revenue_goal": 5000,
            "automation_level": "manual"
        }, headers=headers)
        proj_id = res.json()["id"]
        
        # 5. Check Forecast (should be 200 null)
        res = await client.get(f"/api/v1/lifecycle/{proj_id}/forecast", headers=headers)
        print("Forecast get:", res.status_code, res.text)
        
        # 6. Chat Send
        res = await client.post(f"/api/v1/projects/{proj_id}/chat", json={
            "message": "Generate 3 ICPs"
        }, headers=headers, timeout=300.0)
        print("Chat post:", res.status_code, res.text)

if __name__ == "__main__":
    asyncio.run(test())
