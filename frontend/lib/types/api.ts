export interface ApiEnvelope<T> {
  success: true;
  data: T;
  errors: string[];
}

export interface ApiErrorEnvelope {
  success: false;
  error_type: string;
  errors: string[];
}

export type ErrorType =
  | "UNAUTHORIZED_ERROR"
  | "FORBIDDEN_ERROR"
  | "VALIDATION_ERROR"
  | "NOT_FOUND_ERROR"
  | "ACCOUNT_USES_OAUTH"
  | (string & {});

export interface ApiError {
  status: number;
  errorType: ErrorType;
  message: string;
  errors: string[];
}

export function isApiError(value: unknown): value is ApiError {
  return (
    typeof value === "object" &&
    value !== null &&
    "errorType" in value &&
    "status" in value
  );
}
