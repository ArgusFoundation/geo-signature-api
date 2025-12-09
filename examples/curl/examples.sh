# ARGUS Geo API - cURL Examples

# ============================================================================
# SETUP
# ============================================================================

# Set your API key (replace with your actual key)
# export ARGUS_API_KEY="argus_your_api_key_here"

# Base URL
BASE_URL="https://argus-api-gpcu.onrender.com/api/v1/geo"


# ============================================================================
# 1. GET API INFO (No authentication required)
# ============================================================================

curl "$BASE_URL"


# ============================================================================
# 2. CHECK WALLET PROTECTION STATUS
# ============================================================================

# Replace WALLET_ADDRESS with actual Solana wallet public key
curl -H "Authorization: Bearer $ARGUS_API_KEY" \
  "$BASE_URL/status/WALLET_ADDRESS"

# Example with a real wallet:
# curl -H "Authorization: Bearer argus_abc123..." \
#   "https://argus-api-gpcu.onrender.com/api/v1/geo/status/7xKXabc123..."


# ============================================================================
# 3. VERIFY LOCATION
# ============================================================================

curl -X POST \
  -H "Authorization: Bearer $ARGUS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "walletAddress": "WALLET_ADDRESS",
    "latitude": 40.7128,
    "longitude": -74.0060
  }' \
  "$BASE_URL/verify"


# ============================================================================
# 4. REQUEST TRANSACTION APPROVAL
# ============================================================================

curl -X POST \
  -H "Authorization: Bearer $ARGUS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "walletAddress": "WALLET_ADDRESS",
    "latitude": 40.7128,
    "longitude": -74.0060
  }' \
  "$BASE_URL/request-approval"


# ============================================================================
# ERROR EXAMPLES
# ============================================================================

# Without API key (will fail with 401):
curl "$BASE_URL/status/WALLET_ADDRESS"
# Response: {"error":"API key required","message":"Include your API key..."}

# Invalid API key (will fail with 401):
curl -H "Authorization: Bearer invalid_key" \
  "$BASE_URL/status/WALLET_ADDRESS"
# Response: {"error":"Invalid API key","message":"The provided API key is not valid"}
