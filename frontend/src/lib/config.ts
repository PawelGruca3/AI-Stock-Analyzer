export function getApiBaseUrl() {
  // In the browser we want to hit the backend exposed on the host network.
  // In Docker, you can inject NEXT_PUBLIC_API_BASE_URL at build/runtime.
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
}

