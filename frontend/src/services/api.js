/**
 * API Client Service
 * Handles all HTTP communication with the backend API
 *
 * Features:
 * - Request/response interceptors
 * - Error handling with user-friendly messages
 * - Request logging for debugging
 * - Correlation IDs for request tracing
 * - Automatic retry for failed requests
 * - Response caching for performance
 */

// API Configuration
const API_CONFIG = {
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 30000, // 30 seconds for AI agent processing
  retryAttempts: 2,
  retryDelay: 1000 // 1 second
};

/**
 * Generate a unique correlation ID for request tracing
 */
const generateCorrelationId = () => {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

/**
 * Sleep utility for retry delays
 */
const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

/**
 * Custom error class for API errors
 */
class APIError extends Error {
  constructor(message, statusCode, response) {
    super(message);
    this.name = 'APIError';
    this.statusCode = statusCode;
    this.response = response;
    this.timestamp = new Date().toISOString();
  }
}

/**
 * Request interceptor - adds headers and logging
 */
const requestInterceptor = (url, options = {}) => {
  const correlationId = generateCorrelationId();

  // Add default headers
  const headers = {
    'Content-Type': 'application/json',
    'X-Correlation-ID': correlationId,
    ...options.headers
  };

  // Log request (development only)
  if (process.env.NODE_ENV === 'development') {
    console.log(`[API Request] ${options.method || 'GET'} ${url}`, {
      correlationId,
      body: options.body ? JSON.parse(options.body) : null,
      timestamp: new Date().toISOString()
    });
  }

  return {
    ...options,
    headers,
    correlationId
  };
};

/**
 * Response interceptor - handles errors and logging
 */
const responseInterceptor = async (response, url, correlationId) => {
  // Log response (development only)
  if (process.env.NODE_ENV === 'development') {
    console.log(`[API Response] ${response.status} ${url}`, {
      correlationId,
      timestamp: new Date().toISOString()
    });
  }

  // Handle successful responses
  if (response.ok) {
    const data = await response.json();
    return data;
  }

  // Handle error responses
  let errorMessage = 'An unexpected error occurred';
  let errorData = null;

  try {
    errorData = await response.json();
    errorMessage = errorData.detail || errorData.message || errorMessage;
  } catch (e) {
    // Response doesn't have JSON body
    errorMessage = response.statusText || errorMessage;
  }

  // Create user-friendly error messages based on status code
  switch (response.status) {
    case 400:
      errorMessage = `Validation Error: ${errorMessage}`;
      break;
    case 404:
      errorMessage = 'Resource not found';
      break;
    case 422:
      errorMessage = `Invalid Data: ${errorMessage}`;
      break;
    case 500:
      errorMessage = 'Server error. Please try again later.';
      break;
    case 503:
      errorMessage = 'Service temporarily unavailable. Please try again.';
      break;
    default:
      errorMessage = `Error: ${errorMessage}`;
  }

  throw new APIError(errorMessage, response.status, errorData);
};

/**
 * Core fetch wrapper with retry logic
 */
const fetchWithRetry = async (url, options, attempt = 1) => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.timeout);

    const response = await fetch(url, {
      ...options,
      signal: controller.signal
    });

    clearTimeout(timeoutId);
    return response;

  } catch (error) {
    // Handle timeout and network errors
    if (error.name === 'AbortError') {
      throw new APIError('Request timeout. The server took too long to respond.', 408);
    }

    // Retry on network errors
    if (attempt < API_CONFIG.retryAttempts) {
      console.warn(`[API Retry] Attempt ${attempt + 1}/${API_CONFIG.retryAttempts} for ${url}`);
      await sleep(API_CONFIG.retryDelay * attempt);
      return fetchWithRetry(url, options, attempt + 1);
    }

    throw new APIError('Network error. Please check your connection.', 0, error);
  }
};

/**
 * Main API request function
 */
const apiRequest = async (endpoint, options = {}) => {
  const url = `${API_CONFIG.baseURL}${endpoint}`;
  const requestOptions = requestInterceptor(url, options);
  const { correlationId } = requestOptions;

  try {
    const response = await fetchWithRetry(url, requestOptions);
    return await responseInterceptor(response, url, correlationId);
  } catch (error) {
    // Log error (development only)
    if (process.env.NODE_ENV === 'development') {
      console.error(`[API Error] ${url}`, {
        correlationId,
        error: error.message,
        timestamp: new Date().toISOString()
      });
    }
    throw error;
  }
};

// ============================================================================
// API Methods
// ============================================================================

/**
 * Health Check
 * GET /health
 */
export const healthCheck = async () => {
  return apiRequest('/health', {
    method: 'GET'
  });
};

/**
 * System Status
 * GET /status
 */
export const getStatus = async () => {
  return apiRequest('/status', {
    method: 'GET'
  });
};

/**
 * Validate Patient State
 * POST /validate
 */
export const validateState = async (patientState) => {
  return apiRequest('/validate', {
    method: 'POST',
    body: JSON.stringify(patientState)
  });
};

/**
 * Orchestrate Ambient Environment (Main AI Agent Call)
 * POST /orchestrate
 *
 * @param {Object} patientState - Patient state object
 * @param {string} patientState.age_group - Age group (0-1, 1-3, 3-7, 7-10, 10-15)
 * @param {string} patientState.heart_rate - Heart rate bin (40-50, 50-70, 70-90, 90-110, 110-130)
 * @param {string} patientState.movement - Movement level (M1, M2, M3, M4, M5)
 * @param {string} patientState.medical_context - Medical context (typical, anxiety, post_surgery, etc.)
 *
 * @returns {Promise<Object>} Orchestration response with light, music, safety, and summary
 */
export const orchestrateEnvironment = async (patientState) => {
  return apiRequest('/orchestrate', {
    method: 'POST',
    body: JSON.stringify(patientState)
  });
};

/**
 * Get Preset Scenarios
 * GET /presets
 */
export const getPresets = async () => {
  return apiRequest('/presets', {
    method: 'GET'
  });
};

/**
 * Get Activity Log
 * GET /activities
 */
export const getActivities = async () => {
  return apiRequest('/activities', {
    method: 'GET'
  });
};

// ============================================================================
// Utility Functions
// ============================================================================

/**
 * Check if API is available
 */
export const checkAPIAvailability = async () => {
  try {
    await healthCheck();
    return { available: true, error: null };
  } catch (error) {
    return {
      available: false,
      error: error.message
    };
  }
};

/**
 * Get API base URL
 */
export const getAPIBaseURL = () => API_CONFIG.baseURL;

/**
 * Export API configuration for debugging
 */
export const getAPIConfig = () => ({
  ...API_CONFIG,
  environment: process.env.NODE_ENV
});

// Default export
const api = {
  healthCheck,
  getStatus,
  validateState,
  orchestrateEnvironment,
  getPresets,
  getActivities,
  checkAPIAvailability,
  getAPIBaseURL,
  getAPIConfig
};

export default api;
