
export type AnalyticsStatus =
  | "success"
  | "clarification_required"
  | "unsupported"
  | "generation_error"
  | "validation_error"
  | "execution_error";

export type VisualizationType =
  | "number"
  | "table"
  | "bar"
  | "line"
  | "pie"
  | "none";

export interface AnalyticsRequest {
  question: string;
}

export interface AnalyticsResponse {
  status: AnalyticsStatus;
  question: string;
  model: string | null;
  sql: string | null;
  explanation: string | null;
  clarification: string | null;
  visualization: VisualizationType;

  tables_used: string[];
  assumptions: string[];

  columns: string[];
  rows: Record<string, unknown>[];

  row_count: number;
  truncated: boolean;

  generation_time_seconds: number;
  execution_time_seconds: number;
  total_time_seconds: number;

  warnings: string[];
  error: string | null;
}

export interface AnalyticsHealth {
  status: string;

  database: {
    connected: boolean;
    engine: string;
    database_exists: boolean;
  };

  llm: {
    connected: boolean;
    model: string | null;
    model_available: boolean;
  };

  analytics_ready: boolean;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  analytics?: AnalyticsResponse;
}
