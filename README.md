# ARGUS Geo-Location Signature API v1.0.1

<p align="center">
  <img src="assets/argus-logo.png" alt="ARGUS" width="120" />
</p>

<p align="center">
  <strong>Geographic security verification for Solana wallets</strong>
</p>

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#getting-access">Getting Access</a> •
  <a href="#authentication">Authentication</a> •
  <a href="#endpoints">Endpoints</a> •
  <a href="#examples">Examples</a> •
  <a href="#rate-limits">Rate Limits</a>
</p>

---

## Overview

The ARGUS Geo-Location Signature API enables developers to integrate geographic security verification into their Solana applications. This API allows you to:

- ✅ **Verify wallet protection status** - Check if a wallet has geo-fencing enabled
- ✅ **Validate user location** - Confirm users are within their designated safe zones
- ✅ **Request transaction approval** - Get co-signatures for transactions after location verification

### Use Cases

| Application | How It Works |
|-------------|--------------|
| **DeFi Platforms** | Block large withdrawals if user is outside their safe zone |
| **Wallet Integrations** | Add ARGUS geo-protection as an optional security layer |
| **Smart Contract Gating** | Verify location before processing sensitive operations |
| **Fraud Prevention** | Detect and block access from unusual locations |

---

## Getting Access

The ARGUS Geo API requires authentication via API key. Access is granted on a case-by-case basis to ensure security and prevent abuse.

### How to Request Access

1. **Email us at:** [development@argus.foundation](mailto:development@argus.foundation)
2. **Include in your request:**
   - Your name / organization
   - Project description
   - Expected use case
   - Estimated API usage (requests/day)
3. **We'll review your request** and respond within 24-48 hours
4. **Receive your API key** via secure email

---

## Base URL

```
https://argus-api-gpcu.onrender.com/api/v1/geo
```

---

## Authentication

All protected endpoints require a Bearer token in the `Authorization` header.

```bash
Authorization: Bearer YOUR_API_KEY
```

### Example Request

```bash
curl -H "Authorization: Bearer argus_your_api_key_here" \
  "https://argus-api-gpcu.onrender.com/api/v1/geo/status/YOUR_WALLET_ADDRESS"
```

### Authentication Errors

| Status Code | Error | Description |
|-------------|-------|-------------|
| `401` | `API key required` | No API key provided in request |
| `401` | `Invalid API key` | The API key is not recognized |
| `403` | `API key disabled` | Your API key has been deactivated |
| `429` | `Rate limit exceeded` | Too many requests - wait and retry |

---

## Endpoints

### 1. API Information (Public)

Get information about the API. No authentication required.

```
GET /api/v1/geo
```

**Response:**
```json
{
  "name": "ARGUS Geo API",
  "version": "1.0.1",
  "description": "Geographic security verification for Solana wallets",
  "documentation": "https://github.com/ArgusFoundation/geo-signature-api",
  "endpoints": {
    "GET /api/v1/geo/status/:walletAddress": "Check if wallet has geo-protection enabled",
    "POST /api/v1/geo/verify": "Verify coordinates against user safe zone",
    "POST /api/v1/geo/request-approval": "Request co-signature for transaction"
  },
  "authentication": "Bearer token required",
  "rateLimit": "Varies by tier (default: 1000 requests/hour)"
}
```

---

### 2. Check Wallet Protection Status

Check if a Solana wallet has ARGUS geo-protection enabled.

```
GET /api/v1/geo/status/:walletAddress
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `walletAddress` | string | The Solana wallet public key |

**Response (Protected Wallet):**
```json
{
  "walletAddress": "7xKXabc123...",
  "protected": true,
  "geoRange": 0.5,
  "hasVault": true,
  "hasMultisig": true
}
```

**Response (Unprotected Wallet):**
```json
{
  "walletAddress": "9yZWdef456...",
  "protected": false,
  "message": "Wallet not registered with ARGUS"
}
```

---

### 3. Verify Location

Verify if the provided coordinates are within a wallet's safe zone.

```
POST /api/v1/geo/verify
```

**Request Body:**
```json
{
  "walletAddress": "7xKXabc123...",
  "latitude": 40.7128,
  "longitude": -74.0060
}
```

**Response (Location Verified):**
```json
{
  "walletAddress": "7xKXabc123...",
  "verified": true,
  "distance": "0.23 km",
  "allowedRange": "0.5 km",
  "message": "Location verified - within safe zone"
}
```

**Response (Location Rejected):**
```json
{
  "walletAddress": "7xKXabc123...",
  "verified": false,
  "distance": "15.7 km",
  "allowedRange": "0.5 km",
  "message": "Location outside safe zone"
}
```

---

### 4. Request Transaction Approval

Request approval (and optionally co-signature) for a transaction after location verification.

```
POST /api/v1/geo/request-approval
```

**Request Body:**
```json
{
  "walletAddress": "7xKXabc123...",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "transactionBase64": "BASE64_ENCODED_TRANSACTION" // Optional
}
```

**Response (Approved):**
```json
{
  "approved": true,
  "message": "Location verified - transaction approved",
  "distance": "0.23 km",
  "timestamp": "2025-12-09T14:30:00.000Z"
}
```

**Response (Rejected):**
```json
{
  "approved": false,
  "reason": "Location outside safe zone",
  "distance": "15.7 km",
  "allowedRange": "0.5 km"
}
```

---

## Examples

### JavaScript / Node.js

```javascript
const ARGUS_API_KEY = 'argus_your_api_key_here';
const BASE_URL = 'https://argus-api-gpcu.onrender.com/api/v1/geo';

// Check if wallet has geo-protection
async function checkWalletStatus(walletAddress) {
  const response = await fetch(`${BASE_URL}/status/${walletAddress}`, {
    headers: {
      'Authorization': `Bearer ${ARGUS_API_KEY}`
    }
  });
  return response.json();
}

// Verify user's location
async function verifyLocation(walletAddress, latitude, longitude) {
  const response = await fetch(`${BASE_URL}/verify`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${ARGUS_API_KEY}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ walletAddress, latitude, longitude })
  });
  return response.json();
}

// Usage
const status = await checkWalletStatus('7xKXabc123...');
console.log('Protected:', status.protected);

if (status.protected) {
  const verification = await verifyLocation('7xKXabc123...', 40.7128, -74.0060);
  console.log('Location verified:', verification.verified);
}
```

### Python

```python
import requests

ARGUS_API_KEY = 'argus_your_api_key_here'
BASE_URL = 'https://argus-api-gpcu.onrender.com/api/v1/geo'

headers = {
    'Authorization': f'Bearer {ARGUS_API_KEY}',
    'Content-Type': 'application/json'
}

# Check wallet status
def check_wallet_status(wallet_address):
    response = requests.get(
        f'{BASE_URL}/status/{wallet_address}',
        headers=headers
    )
    return response.json()

# Verify location
def verify_location(wallet_address, latitude, longitude):
    response = requests.post(
        f'{BASE_URL}/verify',
        headers=headers,
        json={
            'walletAddress': wallet_address,
            'latitude': latitude,
            'longitude': longitude
        }
    )
    return response.json()

# Usage
status = check_wallet_status('7xKXabc123...')
print(f"Protected: {status['protected']}")

if status['protected']:
    verification = verify_location('7xKXabc123...', 40.7128, -74.0060)
    print(f"Location verified: {verification['verified']}")
```

### cURL

```bash
# Check wallet status
curl -H "Authorization: Bearer argus_your_api_key_here" \
  "https://argus-api-gpcu.onrender.com/api/v1/geo/status/7xKXabc123"

# Verify location
curl -X POST \
  -H "Authorization: Bearer argus_your_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{"walletAddress":"7xKXabc123","latitude":40.7128,"longitude":-74.0060}' \
  "https://argus-api-gpcu.onrender.com/api/v1/geo/verify"

# Request approval
curl -X POST \
  -H "Authorization: Bearer argus_your_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{"walletAddress":"7xKXabc123","latitude":40.7128,"longitude":-74.0060}' \
  "https://argus-api-gpcu.onrender.com/api/v1/geo/request-approval"
```

---

## Rate Limits

API usage is rate-limited based on your tier:

| Tier | Requests/Hour | Description |
|------|---------------|-------------|
| **Developer** | 1,000 | Default tier for new API keys |
| **Partner** | 10,000 | For verified partners and integrations |
| **Enterprise** | Unlimited | Contact us for custom limits |

### Rate Limit Headers

Each response includes rate limit information:

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 950
X-RateLimit-Reset: 2025-12-09T15:00:00.000Z
```

### Rate Limit Exceeded

```json
{
  "error": "Rate limit exceeded",
  "message": "You have exceeded 1000 requests per hour",
  "resetAt": "2025-12-09T15:00:00.000Z",
  "upgrade": "Contact development@argus.foundation to increase your rate limit"
}
```

---

## Error Handling

All errors follow a consistent format:

```json
{
  "error": "Error type",
  "message": "Human-readable description",
  "field": "Optional - which field caused the error"
}
```

### Common Error Codes

| Status | Error | Resolution |
|--------|-------|------------|
| `400` | Bad Request | Check required fields in your request |
| `401` | Unauthorized | Include valid API key |
| `403` | Forbidden | API key disabled - contact support |
| `404` | Not Found | Wallet not registered with ARGUS |
| `429` | Too Many Requests | Wait for rate limit reset |
| `500` | Server Error | Retry or contact support |

---

## Security Best Practices

1. **Never expose your API key** in client-side code or public repositories
2. **Use environment variables** to store your API key
3. **Implement proper error handling** for all API responses
4. **Cache responses** where appropriate to reduce API calls
5. **Monitor your usage** to stay within rate limits

---

## Support

- **Email:** [development@argus.foundation](mailto:development@argus.foundation)
- **Documentation:** [docs.argus.foundation](https://docs.argus.foundation)
- **Main Website:** [argus.foundation](https://argus.foundation)

---

## Changelog

### v1.0.1 (December 2025)
- Initial public release
- Geographic verification endpoints
- API key authentication system
- Rate limiting by tier

---

## License

This API is provided by ARGUS Foundation. Usage is subject to our [Terms of Service](https://argus.foundation/terms).

---

<p align="center">
  <strong>Built with 🔐 by ARGUS Foundation</strong>
</p>
