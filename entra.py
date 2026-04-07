import requests
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote


@dataclass
class EntraClient:
    tenant_id: str
    client_id: str
    client_secret: str
    _token: str | None = None

    def _get_token(self, scope: str = "https://graph.microsoft.com/.default") -> str:
        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        resp = requests.post(
            url,
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": scope,
            },
        )
        resp.raise_for_status()
        return resp.json()["access_token"]

    def list_users(self, limit: int = 50) -> list[dict[str, Any]]:
        """List users in Entra ID (Microsoft Graph).
        Args:
            limit: Max number of returned items.
        Returns:
            List of user objects as dicts.
        """
        token = self._get_token()
        url = "https://graph.microsoft.com/v1.0/users"
        params = {
            "$top": min(limit, 999),
            "$select": "id,displayName,userPrincipalName,mail,accountEnabled",
        }
        resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        resp.raise_for_status()
        return resp.json().get("value", [])[:limit]

    def search_users(self, query: str, limit: int = 50) -> list[dict[str, Any]]:
        """Search users by displayName, mail, or UPN using Graph $search.
        Note: Requires header ConsistencyLevel: eventual and typically Directory.Read.All.
        Args:
            query: Search string.
            limit: Max number of returned items.
        Returns:
            List of matching user objects as dicts.
        """
        token = self._get_token()
        url = "https://graph.microsoft.com/v1.0/users"
        params = {
            "$top": min(limit, 999),
            "$search": f"\"displayName:{query}\" OR \"mail:{query}\" OR \"userPrincipalName:{query}\"",
            "$select": "id,displayName,userPrincipalName,mail,accountEnabled",
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "ConsistencyLevel": "eventual",
        }
        resp = requests.get(url, headers=headers, params=params)
        resp.raise_for_status()
        return resp.json().get("value", [])[:limit]

    def get_user_profile(self, user_id_or_upn: str) -> dict[str, Any]:
        """Get a user's profile by id or UPN.
        Args:
            user_id_or_upn: User object id or userPrincipalName.
        Returns:
            User profile dict.
        """
        token = self._get_token()
        user_key = quote(user_id_or_upn)
        url = f"https://graph.microsoft.com/v1.0/users/{user_key}"
        params = {
            "$select": (
                "id,displayName,givenName,surname,userPrincipalName,mail,"
                "mobilePhone,businessPhones,jobTitle,department,officeLocation,"
                "accountEnabled,createdDateTime,userType"
            )
        }
        resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        resp.raise_for_status()
        return resp.json()

    def get_user_signin_info(self, user_id: str, limit: int = 25) -> list[dict[str, Any]]:
        """Get sign-in log entries for a given user (most recent first, Graph auditLogs).
        Args:
            user_id: User object id (recommended).
            limit: Max number of returned records.
        Returns:
            List of sign-in events as dicts.
        Permissions:
            Application permissions typically need AuditLog.Read.All (admin consent).
        """
        token = self._get_token()
        import pdb;pdb.set_trace()
        url = "https://graph.microsoft.com/v1.0/auditLogs/signIns"
        params = {
            "$top": min(limit, 999),
            "$orderby": "createdDateTime desc",
            "$filter": f"userId eq '{user_id}'",
            "$select": (
                "id,createdDateTime,userId,userDisplayName,userPrincipalName,"
                "appDisplayName,resourceDisplayName,ipAddress,clientAppUsed,"
                "conditionalAccessStatus,status,deviceDetail,location"
            ),
        }
        resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        resp.raise_for_status()
        return resp.json().get("value", [])[:limit]