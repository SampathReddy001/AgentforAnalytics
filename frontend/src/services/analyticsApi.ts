
import type {
  AnalyticsRequest,
  AnalyticsResponse,
  AnalyticsHealth,
} from "../types/analytics";

const API_URL = (
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function request<T>(
  endpoint: string,
  options: RequestInit = {},
  timeout = 240000
): Promise<T> {

  const controller = new AbortController();

  const timer = setTimeout(
    () => controller.abort(),
    timeout
  );

  try {

    const response = await fetch(
      `${API_URL}${endpoint}`,
      {
        ...options,
        signal: controller.signal,
        headers: {
          "Content-Type": "application/json",
          ...options.headers,
        },
      }
    );

    if (!response.ok) {
      throw new Error(
        `API request failed: ${response.status}`
      );
    }

    return (await response.json()) as T;

  } catch (error) {

    if (
      error instanceof Error &&
      error.name === "AbortError"
    ) {
      throw new Error(
        "The request timed out. Please try again."
      );
    }

    throw error;

  } finally {

    clearTimeout(timer);

  }
}

export async function analyzeQuestion(
  question: string
): Promise<AnalyticsResponse> {

  const body: AnalyticsRequest = {
    question,
  };

  return request<AnalyticsResponse>(
    "/api/analytics/query",
    {
      method: "POST",
      body: JSON.stringify(body),
    }
  );
}

export async function getAnalyticsHealth():
  Promise<AnalyticsHealth> {

  return request<AnalyticsHealth>(
    "/api/analytics/health",
    {
      method: "GET",
    },
    20000
  );
}
