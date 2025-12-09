"""
ARGUS Geo-Location Signature API - Python SDK Example

This is an example implementation showing how to integrate
with the ARGUS Geo API in your Python applications.

Version: 1.0.1
Author: ARGUS Foundation
License: MIT
"""

import requests
from typing import Optional, Dict, Any


class ArgusGeoAPI:
    """
    ARGUS Geo-Location Signature API Client
    
    Usage:
        argus = ArgusGeoAPI('argus_your_api_key_here')
        status = argus.get_wallet_status('7xKXabc123...')
    """
    
    def __init__(self, api_key: str, base_url: str = None):
        """
        Initialize the ARGUS Geo API client
        
        Args:
            api_key: Your ARGUS API key (contact development@argus.foundation)
            base_url: Optional custom API base URL
        """
        if not api_key:
            raise ValueError('API key is required. Contact development@argus.foundation to get one.')
        
        self.api_key = api_key
        self.base_url = base_url or 'https://argus-api-gpcu.onrender.com/api/v1/geo'
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
    
    def _request(self, method: str, endpoint: str, data: Dict = None) -> Dict[str, Any]:
        """Make an authenticated request to the API"""
        url = f'{self.base_url}{endpoint}'
        
        response = self.session.request(method, url, json=data)
        result = response.json()
        
        if not response.ok:
            raise APIError(
                message=result.get('message', 'API request failed'),
                status_code=response.status_code,
                data=result
            )
        
        return result
    
    def get_wallet_status(self, wallet_address: str) -> Dict[str, Any]:
        """
        Check if a wallet has ARGUS geo-protection enabled
        
        Args:
            wallet_address: Solana wallet public key
            
        Returns:
            dict: Wallet protection status
            {
                "walletAddress": "...",
                "protected": true/false,
                "geoRange": 0.5,  # km
                "hasVault": true/false,
                "hasMultisig": true/false
            }
        """
        if not wallet_address:
            raise ValueError('wallet_address is required')
        
        return self._request('GET', f'/status/{wallet_address}')
    
    def verify_location(
        self, 
        wallet_address: str, 
        latitude: float, 
        longitude: float
    ) -> Dict[str, Any]:
        """
        Verify if coordinates are within a wallet's safe zone
        
        Args:
            wallet_address: Solana wallet public key
            latitude: User's latitude
            longitude: User's longitude
            
        Returns:
            dict: Location verification result
            {
                "walletAddress": "...",
                "verified": true/false,
                "distance": "0.23 km",
                "allowedRange": "0.5 km",
                "message": "..."
            }
        """
        if not wallet_address:
            raise ValueError('wallet_address is required')
        if latitude is None or longitude is None:
            raise ValueError('latitude and longitude are required')
        
        return self._request('POST', '/verify', {
            'walletAddress': wallet_address,
            'latitude': latitude,
            'longitude': longitude
        })
    
    def request_approval(
        self, 
        wallet_address: str, 
        latitude: float, 
        longitude: float,
        transaction_base64: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Request approval for a transaction after location verification
        
        Args:
            wallet_address: Solana wallet public key
            latitude: User's latitude
            longitude: User's longitude
            transaction_base64: Optional base64 encoded transaction
            
        Returns:
            dict: Approval result
            {
                "approved": true/false,
                "message": "...",
                "distance": "0.23 km",
                "timestamp": "2025-12-09T14:30:00.000Z"
            }
        """
        if not wallet_address:
            raise ValueError('wallet_address is required')
        if latitude is None or longitude is None:
            raise ValueError('latitude and longitude are required')
        
        data = {
            'walletAddress': wallet_address,
            'latitude': latitude,
            'longitude': longitude
        }
        
        if transaction_base64:
            data['transactionBase64'] = transaction_base64
        
        return self._request('POST', '/request-approval', data)
    
    def is_protected(self, wallet_address: str) -> bool:
        """
        Check if wallet is protected (convenience method)
        
        Args:
            wallet_address: Solana wallet public key
            
        Returns:
            bool: True if wallet has geo-protection
        """
        status = self.get_wallet_status(wallet_address)
        return status.get('protected', False)
    
    def is_location_valid(
        self, 
        wallet_address: str, 
        latitude: float, 
        longitude: float
    ) -> bool:
        """
        Verify location and return boolean (convenience method)
        
        Args:
            wallet_address: Solana wallet public key
            latitude: User's latitude
            longitude: User's longitude
            
        Returns:
            bool: True if location is within safe zone
        """
        result = self.verify_location(wallet_address, latitude, longitude)
        return result.get('verified', False)


class APIError(Exception):
    """Custom exception for API errors"""
    
    def __init__(self, message: str, status_code: int, data: Dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.data = data or {}


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

def main():
    """Example usage of the ARGUS Geo API"""
    
    # Initialize the client
    argus = ArgusGeoAPI('argus_your_api_key_here')
    
    try:
        # Example 1: Check if a wallet has geo-protection
        print('--- Checking wallet status ---')
        status = argus.get_wallet_status('7xKXabc123...')
        print(f"Protected: {status['protected']}")
        if status['protected']:
            print(f"Geo Range: {status.get('geoRange', 'N/A')} km")
        
        # Example 2: Verify user's location
        print('\n--- Verifying location ---')
        verification = argus.verify_location(
            wallet_address='7xKXabc123...',
            latitude=40.7128,
            longitude=-74.0060
        )
        print(f"Verified: {verification['verified']}")
        print(f"Distance: {verification['distance']}")
        
        # Example 3: Request transaction approval
        print('\n--- Requesting approval ---')
        approval = argus.request_approval(
            wallet_address='7xKXabc123...',
            latitude=40.7128,
            longitude=-74.0060
        )
        print(f"Approved: {approval['approved']}")
        print(f"Message: {approval['message']}")
        
        # Example 4: Quick boolean checks
        print('\n--- Quick checks ---')
        is_protected = argus.is_protected('7xKXabc123...')
        print(f"Is wallet protected? {is_protected}")
        
        is_valid = argus.is_location_valid('7xKXabc123...', 40.7128, -74.0060)
        print(f"Is location valid? {is_valid}")
        
    except APIError as e:
        print(f"API Error: {e}")
        if e.status_code == 401:
            print("Invalid API key. Contact development@argus.foundation for access.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == '__main__':
    main()
