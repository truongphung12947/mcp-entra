import os
from fastmcp import FastMCP
from entra import EntraClient

mcp = FastMCP("Entra ID MCP Server")

client = EntraClient(
    tenant_id=os.environ["TENANT_ID"],
    client_id=os.environ["CLIENT_ID"],
    client_secret=os.environ["CLIENT_SECRET"],
)


@mcp.tool()
def list_users(limit: int = 50) -> list[dict]:
    """
    List Entra ID users (id, displayName, userPrincipalName, mail, accountEnabled).
    Use this to discover user IDs for other Entra tools (profile and sign-in info).
    """
    return client.list_users(limit=limit)


@mcp.tool()
def search_users(query: str, limit: int = 50) -> list[dict]:
    """
    Search Entra ID users by displayName, mail, or userPrincipalName.
    Useful when you only have a partial name/email/UPN.
    """
    return client.search_users(query=query, limit=limit)


@mcp.tool()
def get_user_profile(user_id_or_upn: str) -> dict:
    """
    Get a single user's profile by user id or UPN.
    """
    return client.get_user_profile(user_id_or_upn=user_id_or_upn)


@mcp.tool()
def get_user_signin_info(user_id: str, limit: int = 25) -> list[dict]:
    """
    Get recent sign-in log events for a given user (by userId).
    Requires Graph audit log permissions (e.g., AuditLog.Read.All).
    """
    return client.get_user_signin_info(user_id=user_id, limit=limit)


if __name__ == "__main__":
    mcp.run()