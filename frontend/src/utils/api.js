// API client helper for communicating with the Django backend
// Uses VITE_API_URL in local dev (.env.local), or same-origin relative URLs on aaPanel production.
const BASE_URL = (import.meta.env.VITE_API_URL ?? '').replace(/\/+$/, '');

class ApiClient {
  constructor() {
    this.accessToken = localStorage.getItem('paynex_access_token') || null;
    this.refreshToken = localStorage.getItem('paynex_refresh_token') || null;
  }

  setTokens(access, refresh) {
    this.accessToken = access;
    this.refreshToken = refresh;
    if (access) localStorage.setItem('paynex_access_token', access);
    else localStorage.removeItem('paynex_access_token');
    
    if (refresh) localStorage.setItem('paynex_refresh_token', refresh);
    else localStorage.removeItem('paynex_refresh_token');
  }

  logout() {
    this.setTokens(null, null);
    localStorage.removeItem('paynex_merchant');
    localStorage.removeItem('paynex_is_admin');
  }

  async request(path, options = {}) {
    const url = `${BASE_URL}${path}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    const config = {
      ...options,
      headers,
    };

    if (options.body && typeof options.body === 'object') {
      config.body = JSON.stringify(options.body);
    }

    try {
      const response = await fetch(url, config);
      
      // Handle unauthorized automatically (token expired)
      if (response.status === 401 && this.refreshToken) {
        const refreshed = await this.tryTokenRefresh();
        if (refreshed) {
          // Retry the original request
          headers['Authorization'] = `Bearer ${this.accessToken}`;
          return this.request(path, options);
        } else {
          this.logout();
          window.location.href = path.startsWith('/admin-api') ? '/#/wp-ctrl-8x4k/login' : '/#/merchant/login';
          throw new Error('Session expired. Please log in again.');
        }
      }

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || errorData.message || `HTTP error ${response.status}`);
      }

      // If response body is empty or success string
      const text = await response.text();
      try {
        return JSON.parse(text);
      } catch (e) {
        return text;
      }
    } catch (error) {
      console.error(`API Request failed for ${path}:`, error);
      throw error;
    }
  }

  async tryTokenRefresh() {
    try {
      const response = await fetch(`${BASE_URL}/api/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh: this.refreshToken }),
      });
      if (response.ok) {
        const data = await response.json();
        this.setTokens(data.access, this.refreshToken);
        return true;
      }
    } catch (e) {
      console.error('Failed to refresh JWT token:', e);
    }
    return false;
  }

  get(path, options = {}) {
    return this.request(path, { ...options, method: 'GET' });
  }

  post(path, body, options = {}) {
    return this.request(path, { ...options, method: 'POST', body });
  }

  put(path, body, options = {}) {
    return this.request(path, { ...options, method: 'PUT', body });
  }

  patch(path, body, options = {}) {
    return this.request(path, { ...options, method: 'PATCH', body });
  }

  delete(path, options = {}) {
    return this.request(path, { ...options, method: 'DELETE' });
  }
}

export const api = new ApiClient();
