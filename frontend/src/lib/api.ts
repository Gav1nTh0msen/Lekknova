const API_BASE_URL = "http://localhost:8000/api/v1";

let token: string | null = null;

export function setToken(newToken: string): void {
  token = newToken;
}

export function getToken(): string | null {
  return token;
}

export function clearToken(): void {
  token = null;
}

export async function apiFetch(
  path: string,
  options: RequestInit = {}
): Promise<any> {
  const headers = new Headers(options.headers);

  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  if (token !== null) {
    headers.set("Authorization", "Bearer " + token);
  }

  const response = await fetch(API_BASE_URL + path, { ...options, headers });

  if (!response.ok) {
    let message = "Request failed";
    try {
      const errorData = await response.json();
      message = errorData.detail || "Request failed";
    } catch {
      // response body wasn't JSON, keep the default message
    }
    throw new Error(message);
  }

  if (response.status === 204) {
    return null;
  }

  return await response.json();
}
