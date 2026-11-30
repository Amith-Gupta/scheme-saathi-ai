const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || `Request failed with status ${response.status}`);
  }
  return data;
}

export function fetchHealth() {
  return request('/api/health');
}

export function fetchSchemes({ language = 'en', category = 'All', search = '', includeSamples = true } = {}) {
  const params = new URLSearchParams({
    lang: language,
    include_samples: String(includeSamples),
  });
  if (category && category !== 'All') params.set('category', category);
  if (search.trim()) params.set('search', search.trim());
  return request(`/api/schemes?${params.toString()}`);
}

export function fetchSchemeDetail(slug, language = 'en') {
  return request(`/api/schemes/${encodeURIComponent(slug)}?lang=${encodeURIComponent(language)}`);
}

export function discoverSchemesApi({
  language = 'en',
  profile = {},
  search = '',
  searchMode = 'profile',
  includeNotEligible = false,
  includeSamples = true,
}) {
  return request('/api/discover', {
    method: 'POST',
    body: JSON.stringify({
      language,
      profile,
      search: search.trim(),
      search_mode: searchMode,
      include_not_eligible: includeNotEligible,
      include_samples: includeSamples,
    }),
  });
}

export function checkEligibilityApi({ slug, language = 'en', profile = {} }) {
  return request('/api/eligibility', {
    method: 'POST',
    body: JSON.stringify({ slug, language, profile }),
  });
}

export function sendChatMessage({
  sessionId,
  clientId = '',
  message,
  language = 'en',
  profile = {},
  useProfile = false,
}) {
  return request('/api/chat', {
    method: 'POST',
    body: JSON.stringify({
      session_id: sessionId,
      client_id: clientId,
      message,
      language,
      profile,
      use_profile: useProfile,
    }),
  });
}

export function fetchChatSessions(clientId = '') {
  const qs = clientId ? `?client_id=${encodeURIComponent(clientId)}` : '';
  return request(`/api/chat/sessions${qs}`);
}

export function fetchChatHistory(sessionId, language = 'en') {
  return request(
    `/api/chat/${encodeURIComponent(sessionId)}?lang=${encodeURIComponent(language)}`
  );
}

