import httpx

CRM_URL = "https://jsonplaceholder.typicode.com/users"

async def fetch_customers():
    """Fetch raw customer data from CRM system."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(CRM_URL) 
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        print(f"CRM fetch failed: {e}")
        return []