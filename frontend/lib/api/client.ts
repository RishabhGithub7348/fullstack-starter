import axios, { AxiosError } from "axios";
import type { ApiError, ErrorType } from "@/lib/types/api";
import { emitUnauthorized } from "./auth-events";

/**
 * Browser-side HTTP client. ALL feature data fetchers go through this — it
 * targets our own BFF (`/api/v1/*`), which forwards to the backend with the
 * session cookie. Never call the backend directly.
 *
 * `withCredentials` is essential — it sends the HttpOnly session cookie.
 */
const baseURL =
  typeof window === "undefined"
    ? `${process.env.NEXT_PUBLIC_APP_URL ?? "http://localhost:3000"}/api/v1`
    : "/api/v1";

export const apiClient = axios.create({
  baseURL,
  headers: { "Content-Type": "application/json" },
  withCredentials: true,
});

// Unwrap the {success, data, errors} envelope: on success return `data`; on a
// logical failure or transport error, reject with a typed ApiError.
apiClient.interceptors.response.use(
  (response) => {
    const body = response.data;
    if (body && typeof body === "object" && "success" in body) {
      if (body.success === false) {
        return Promise.reject(normalizeEnvelopeError(response.status, body));
      }
      response.data = body.data;
    }
    return response;
  },
  (error: AxiosError<{ error_type?: string; errors?: string[]; message?: string }>) => {
    const status = error.response?.status ?? 0;
    const data = error.response?.data;

    const apiError: ApiError = {
      status,
      errorType: (data?.error_type as ErrorType) ?? inferErrorType(status),
      message: data?.errors?.[0] ?? data?.message ?? error.message ?? "Request failed",
      errors: data?.errors ?? [],
    };

    if (apiError.errorType === "UNAUTHORIZED_ERROR" || status === 401) {
      emitUnauthorized();
    }
    return Promise.reject(apiError);
  },
);

function normalizeEnvelopeError(
  status: number,
  body: { error_type?: string; errors?: string[] },
): ApiError {
  const apiError: ApiError = {
    status,
    errorType: (body.error_type as ErrorType) ?? inferErrorType(status),
    message: body.errors?.[0] ?? "Request failed",
    errors: body.errors ?? [],
  };
  if (apiError.errorType === "UNAUTHORIZED_ERROR" || status === 401) {
    emitUnauthorized();
  }
  return apiError;
}

function inferErrorType(status: number): ErrorType {
  if (status === 401) return "UNAUTHORIZED_ERROR";
  if (status === 403) return "FORBIDDEN_ERROR";
  if (status === 404) return "NOT_FOUND_ERROR";
  if (status === 422) return "VALIDATION_ERROR";
  return "UNKNOWN_ERROR";
}
