const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api/v1';

const ACCESS_TOKEN_KEY = 'naami_access_token';
const REFRESH_TOKEN_KEY = 'naami_refresh_token';
const SESSION_KEY = 'naami_session';

const FALLBACK_ERROR = 'Something went wrong. Please try again.';

const toQueryString = (params = {}) => {
  const entries = Object.entries(params).filter(([, value]) => value !== undefined && value !== null && value !== '');
  return new URLSearchParams(entries).toString();
};

const safeParseJson = async (response) => {
  const text = await response.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
};

const getErrorMessage = (payload, fallback = FALLBACK_ERROR) => {
  if (!payload) return fallback;
  if (typeof payload === 'string') return payload;
  return payload.error || payload.detail || payload.message || fallback;
};

const getStoredTokens = () => ({
  accessToken: localStorage.getItem(ACCESS_TOKEN_KEY),
  refreshToken: localStorage.getItem(REFRESH_TOKEN_KEY),
});

const setStoredTokens = (accessToken, refreshToken) => {
  if (accessToken) {
    localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
  }
  if (refreshToken) {
    localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
  }
};

export const clearSession = () => {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  localStorage.removeItem(SESSION_KEY);
};

export const getSession = () => {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
};

const setSession = (user) => {
  if (!user) return;
  localStorage.setItem(SESSION_KEY, JSON.stringify(user));
};

const persistAuth = (payload) => {
  if (!payload || typeof payload !== 'object') return;
  setStoredTokens(payload.access_token, payload.refresh_token);
  if (payload.user) {
    setSession(payload.user);
  }
};

const apiRequest = async (path, options = {}) => {
  const {
    method = 'GET',
    body,
    auth = true,
    headers = {},
    _retry = false,
  } = options;

  const { accessToken } = getStoredTokens();
  const requestHeaders = { ...headers };

  if (!(body instanceof FormData) && !requestHeaders['Content-Type']) {
    requestHeaders['Content-Type'] = 'application/json';
  }

  if (auth && accessToken) {
    requestHeaders.Authorization = `Bearer ${accessToken}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: requestHeaders,
    body: body === undefined ? undefined : (body instanceof FormData ? body : JSON.stringify(body)),
  });

  const payload = await safeParseJson(response);

  if (response.status === 401 && auth && !_retry) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      return apiRequest(path, { ...options, _retry: true });
    }
  }

  if (!response.ok || (payload && payload.success === false)) {
    throw new Error(getErrorMessage(payload, `Request failed (${response.status})`));
  }

  return payload;
};

const refreshAccessToken = async () => {
  const { refreshToken } = getStoredTokens();
  if (!refreshToken) return false;

  try {
    const payload = await apiRequest('/auth/refresh', {
      method: 'POST',
      auth: false,
      body: { refresh_token: refreshToken },
      _retry: true,
    });
    if (!payload?.access_token) {
      clearSession();
      return false;
    }
    setStoredTokens(payload.access_token, payload.refresh_token || refreshToken);
    return true;
  } catch {
    clearSession();
    return false;
  }
};

export const sendOtp = async (email) => {
  return apiRequest('/auth/signup', {
    method: 'POST',
    auth: false,
    body: { email },
  });
};

export const resendSignupLink = async (email) => {
  return apiRequest('/auth/signup/resend', {
    method: 'POST',
    auth: false,
    body: { email },
  });
};

export const verifyOtp = async (email) => {
  const payload = await apiRequest('/auth/signup/verify', {
    method: 'POST',
    auth: false,
    body: { email },
  });
  persistAuth(payload);
  return payload;
};

export const signUp = async ({
  name,
  collegeId,
  course,
  year,
  phone,
  secondaryEmail,
  password,
}) => {
  const payload = await apiRequest('/auth/signup/complete', {
    method: 'POST',
    auth: true,
    body: {
      name,
      college_id: collegeId,
      course,
      year,
      phone,
      secondary_email: secondaryEmail || null,
      password,
    },
  });

  if (payload?.user) {
    const current = getSession() || {};
    setSession({ ...current, ...payload.user });
  }

  return payload;
};

export const login = async (email, password) => {
  const payload = await apiRequest('/auth/login', {
    method: 'POST',
    auth: false,
    body: { email, password },
  });
  persistAuth(payload);
  return payload;
};

export const requestPasswordReset = async (email) => {
  return apiRequest('/auth/password/reset/request', {
    method: 'POST',
    auth: false,
    body: { email },
  });
};

export const fetchColleges = async ({ search = '', page = 1, limit = 200 } = {}) => {
  const query = toQueryString({ search, page, limit });
  const payload = await apiRequest(`/colleges/?${query}`, { auth: false });
  return payload?.data || [];
};

export const fetchExploreFeatured = async (limit = 10) => {
  const query = toQueryString({ limit });
  const payload = await apiRequest(`/events/explore/featured?${query}`, { auth: false });
  return payload?.data || [];
};

export const fetchExploreCategories = async () => {
  const payload = await apiRequest('/events/explore/categories', { auth: false });
  return payload?.data || [];
};

export const fetchExploreGrid = async ({ page = 1, limit = 12, category, search } = {}) => {
  const query = toQueryString({ page, limit, category, search });
  const payload = await apiRequest(`/events/explore/grid?${query}`, { auth: false });
  return payload?.data || [];
};

export const fetchFeedPosts = async ({ limit = 20, offset = 0 } = {}) => {
  const query = toQueryString({ limit, offset });
  const payload = await apiRequest(`/feed/posts?${query}`);
  return payload?.data || [];
};

export const fetchHighlightsFeed = async () => {
  const payload = await apiRequest('/feed/highlights/feed');
  return payload?.data || [];
};

export const fetchMyRegistrations = async ({ page = 1, limit = 50 } = {}) => {
  const query = toQueryString({ page, limit });
  const payload = await apiRequest(`/registrations/my?${query}`);
  return payload?.data || [];
};

export const fetchNotifications = async () => {
  const payload = await apiRequest('/notifications/');
  return payload?.notifications || payload?.data || [];
};

export const markNotificationRead = async (notificationId) => {
  return apiRequest(`/notifications/${notificationId}/read`, {
    method: 'PATCH',
  });
};

export const markAllNotificationsRead = async () => {
  return apiRequest('/notifications/read-all', {
    method: 'PATCH',
  });
};

export const fetchMyProfile = async () => {
  const payload = await apiRequest('/users/me');
  return payload?.data || null;
};

export const COURSE_LIST = [
  'B.Tech Computer Science', 'B.Tech Electronics', 'B.Tech Mechanical',
  'B.Tech Civil', 'B.Tech Electrical', 'B.Tech Chemical',
  'B.E. Computer Engineering', 'BCA', 'B.Sc Computer Science',
  'B.Sc Electronics', 'MBA', 'M.Tech Computer Science',
  'M.Tech Data Science', 'MCA', 'B.Des', 'B.Arch',
  'BBA', 'B.Com', 'B.A.', 'M.Sc',
];

export const YEAR_LIST = ['1st Year', '2nd Year', '3rd Year', '4th Year', '5th Year', 'Alumni'];

export const COLLEGE_LIST = [
  'IIT Bombay', 'IIT Delhi', 'IIT Madras', 'IIT Kanpur', 'IIT Kharagpur',
  'IIT Roorkee', 'IIT Guwahati', 'BITS Pilani', 'BITS Goa', 'BITS Hyderabad',
  'NIT Trichy', 'NIT Warangal', 'NIT Surathkal', 'NIT Calicut',
  'VIT Vellore', 'Manipal Institute of Technology', 'SRM University',
  'Delhi University', 'Jadavpur University', 'Anna University',
  'Pune University', 'IIIT Hyderabad', 'IIIT Delhi', 'Amity University',
  'Thapar University', 'Symbiosis Institute of Technology',
];

export const hasAccessToken = () => Boolean(getStoredTokens().accessToken);
