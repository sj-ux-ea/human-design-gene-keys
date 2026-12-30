# Inner Atlas staging gateway

ChatGPT signs in through Auth0 using Google. The gateway accepts access tokens for approved testers. Only the gateway service account needs Cloud Run Invoker on the private chart service. The gateway exposes discovery and accepts authenticated MCP POST requests. It supports the current stateless JSON service.

## Setup after approval

1. Use a dedicated staging Auth0 tenant. Create a Google social connection. Copy its callback URL (`https://<tenant-domain>/login/callback`) into Google's web client redirect URIs. Store the Google client ID and secret in that connection. Limit the Google consent screen to test users.
2. Create an Auth0 regular web application for ChatGPT. Enable only that Google connection. Set the allowed callback URL to the exact redirect shown by ChatGPT. Enable authorization code with PKCE S256 and require PKCE. Use predefined client credentials in ChatGPT. Keep the Auth0 secret in the connector. Check [OpenAI authentication](https://developers.openai.com/apps-sdk/build/auth/).
3. Reserve a separate Cloud Run gateway service name. Use its deterministic HTTPS URL plus `/mcp` as the Auth0 API identifier and tenant default audience. Use RS256, the standard Auth0 token profile with azp, a short access token lifetime and the `charts:read` permission. Grant it to testers. Reconnect after expiry. Verify discovery and audience with the actual tenant.
4. Build from this directory. Set GATEWAY_HOST and BACKEND_HOST to the gateway and private service hostnames, AUTH0_HOST to the tenant domain, and CHATGPT_CLIENT_ID to the Auth0 application ID. Use bare hostnames. Set TESTER_SUBJECTS from Secret Manager to comma-separated Google user IDs from Auth0, each in the form `google-oauth2|digits`. Keep actual IDs outside Git.
5. Use a dedicated runtime service account. Grant it invoker on the chart service only. Keep the chart service IAM protected. After approval, allow internet access to the gateway for discovery and OAuth challenges. Configure ChatGPT with the gateway MCP URL and OAuth.
6. Verify anonymous discovery, a 401 challenge for anonymous MCP, denial for an unlisted account, then tool discovery and a synthetic chart with an approved tester. Check direct anonymous backend access still fails. Run the ChatGPT evals.

Offline check from the repository root using Python 3.12 and the root requirements file: `python -m unittest test_gateway`. Tests simulate signing keys, metadata and backend responses. Live login requires the tenant and both services.
