/**
 * ARGUS Geo-Location Signature API - JavaScript SDK Example
 * 
 * This is an example implementation showing how to integrate
 * with the ARGUS Geo API in your JavaScript/Node.js applications.
 * 
 * @version 1.0.1
 * @author ARGUS Foundation
 * @license MIT
 */

class ArgusGeoAPI {
    /**
     * Initialize the ARGUS Geo API client
     * @param {string} apiKey - Your ARGUS API key
     * @param {object} options - Optional configuration
     */
    constructor(apiKey, options = {}) {
        if (!apiKey) {
            throw new Error('API key is required. Contact development@argus.foundation to get one.');
        }
        
        this.apiKey = apiKey;
        this.baseUrl = options.baseUrl || 'https://argus-api-gpcu.onrender.com/api/v1/geo';
        this.timeout = options.timeout || 30000;
    }

    /**
     * Make an authenticated request to the API
     * @private
     */
    async _request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        
        const config = {
            ...options,
            headers: {
                'Authorization': `Bearer ${this.apiKey}`,
                'Content-Type': 'application/json',
                ...options.headers
            }
        };

        const response = await fetch(url, config);
        const data = await response.json();

        if (!response.ok) {
            const error = new Error(data.message || 'API request failed');
            error.status = response.status;
            error.data = data;
            throw error;
        }

        return data;
    }

    /**
     * Check if a wallet has ARGUS geo-protection enabled
     * @param {string} walletAddress - Solana wallet public key
     * @returns {Promise<object>} Wallet protection status
     */
    async getWalletStatus(walletAddress) {
        if (!walletAddress) {
            throw new Error('walletAddress is required');
        }
        return this._request(`/status/${walletAddress}`);
    }

    /**
     * Verify if coordinates are within a wallet's safe zone
     * @param {string} walletAddress - Solana wallet public key
     * @param {number} latitude - User's latitude
     * @param {number} longitude - User's longitude
     * @returns {Promise<object>} Location verification result
     */
    async verifyLocation(walletAddress, latitude, longitude) {
        if (!walletAddress || latitude === undefined || longitude === undefined) {
            throw new Error('walletAddress, latitude, and longitude are required');
        }
        
        return this._request('/verify', {
            method: 'POST',
            body: JSON.stringify({ walletAddress, latitude, longitude })
        });
    }

    /**
     * Request approval for a transaction after location verification
     * @param {string} walletAddress - Solana wallet public key
     * @param {number} latitude - User's latitude
     * @param {number} longitude - User's longitude
     * @param {string} transactionBase64 - Optional base64 encoded transaction
     * @returns {Promise<object>} Approval result
     */
    async requestApproval(walletAddress, latitude, longitude, transactionBase64 = null) {
        if (!walletAddress || latitude === undefined || longitude === undefined) {
            throw new Error('walletAddress, latitude, and longitude are required');
        }
        
        const body = { walletAddress, latitude, longitude };
        if (transactionBase64) {
            body.transactionBase64 = transactionBase64;
        }
        
        return this._request('/request-approval', {
            method: 'POST',
            body: JSON.stringify(body)
        });
    }

    /**
     * Check if wallet is protected (convenience method)
     * @param {string} walletAddress - Solana wallet public key
     * @returns {Promise<boolean>} True if wallet has geo-protection
     */
    async isProtected(walletAddress) {
        const status = await this.getWalletStatus(walletAddress);
        return status.protected === true;
    }

    /**
     * Verify location and return boolean (convenience method)
     * @param {string} walletAddress - Solana wallet public key
     * @param {number} latitude - User's latitude
     * @param {number} longitude - User's longitude
     * @returns {Promise<boolean>} True if location is within safe zone
     */
    async isLocationValid(walletAddress, latitude, longitude) {
        const result = await this.verifyLocation(walletAddress, latitude, longitude);
        return result.verified === true;
    }
}

// ============================================================================
// USAGE EXAMPLES
// ============================================================================

async function examples() {
    // Initialize the client
    const argus = new ArgusGeoAPI('argus_your_api_key_here');

    try {
        // Example 1: Check if a wallet has geo-protection
        console.log('--- Checking wallet status ---');
        const status = await argus.getWalletStatus('7xKXabc123...');
        console.log('Protected:', status.protected);
        console.log('Geo Range:', status.geoRange, 'km');

        // Example 2: Verify user's location
        console.log('\n--- Verifying location ---');
        const verification = await argus.verifyLocation(
            '7xKXabc123...',
            40.7128,  // latitude
            -74.0060  // longitude
        );
        console.log('Verified:', verification.verified);
        console.log('Distance:', verification.distance);

        // Example 3: Request transaction approval
        console.log('\n--- Requesting approval ---');
        const approval = await argus.requestApproval(
            '7xKXabc123...',
            40.7128,
            -74.0060
        );
        console.log('Approved:', approval.approved);
        console.log('Message:', approval.message);

        // Example 4: Quick boolean checks
        console.log('\n--- Quick checks ---');
        const isProtected = await argus.isProtected('7xKXabc123...');
        console.log('Is wallet protected?', isProtected);

        const isValid = await argus.isLocationValid('7xKXabc123...', 40.7128, -74.0060);
        console.log('Is location valid?', isValid);

    } catch (error) {
        console.error('Error:', error.message);
        if (error.status === 401) {
            console.error('Invalid API key. Contact development@argus.foundation for access.');
        }
    }
}

// Export for use as module
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ArgusGeoAPI;
}

// Export for ES modules
export default ArgusGeoAPI;
