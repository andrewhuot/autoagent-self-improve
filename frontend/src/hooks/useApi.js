import { useState, useCallback } from 'react';

const API_BASE = '/api';

export function useApi() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const request = useCallback(async (method, path, body = null) => {
    setLoading(true);
    setError(null);
    try {
      const opts = {
        method,
        headers: { 'Content-Type': 'application/json' },
      };
      if (body) {
        opts.body = JSON.stringify(body);
      }
      const res = await fetch(`${API_BASE}${path}`, opts);
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Request failed: ${res.status}`);
      }
      const data = await res.json();
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const get = useCallback((path) => request('GET', path), [request]);
  const post = useCallback((path, body) => request('POST', path, body), [request]);
  const put = useCallback((path, body) => request('PUT', path, body), [request]);
  const del = useCallback((path) => request('DELETE', path), [request]);

  return { get, post, put, del, loading, error };
}
