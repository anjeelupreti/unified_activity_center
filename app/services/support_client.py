import httpx

SUPPORT_URL = "https://jsonplaceholder.typicode.com/posts"

async def fetch_tickets():
    """Fetch raw ticket data from support system."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(SUPPORT_URL)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        print(f"Support fetch failed: {e}")
        return []