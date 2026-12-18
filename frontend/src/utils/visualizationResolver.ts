
import type {
  AnalyticsResponse,
  VisualizationType,
} from "../types/analytics";

export interface ChartConfig {
  type: VisualizationType;
  xKey: string;
  yKeys: string[];
  data: Record<string, string | number | null>[];
}

export function toNumeric(
  value: unknown
): number | null {

  if (
    typeof value !== "number" &&
    typeof value !== "string"
  ) {
    return null;
  }

  if (
    typeof value === "string" &&
    value.trim() === ""
  ) {
    return null;
  }

  const numeric = Number(value);

  return Number.isFinite(numeric)
    ? numeric
    : null;
}

export function resolveVisualization(
  result: AnalyticsResponse
): ChartConfig {

  const fallback: ChartConfig = {
    type: "table",
    xKey: "",
    yKeys: [],
    data: [],
  };

  if (
    result.status !== "success" ||
    result.rows.length === 0
  ) {
    return {
      ...fallback,
      type: "none",
    };
  }

  if (
    result.visualization === "number" &&
    result.rows.length === 1 &&
    result.columns.length === 1
  ) {
    return {
      ...fallback,
      type: "number",
    };
  }

  if (
    !["bar", "line", "pie"].includes(
      result.visualization
    )
  ) {
    return fallback;
  }

  if (
    result.columns.length < 2 ||
    result.truncated
  ) {
    return fallback;
  }

  const xKey = result.columns[0];

  const yKeys = result.columns.slice(1);

  const validMetrics = yKeys.every((key) => {

    const values = result.rows.map(
      (row) => row[key]
    );

    return (
      values.some(
        (value) => toNumeric(value) !== null
      ) &&
      values.every(
        (value) =>
          value === null ||
          toNumeric(value) !== null
      )
    );

  });

  if (!validMetrics) {
    return fallback;
  }

  const labels = result.rows.map(
    (row) => String(row[xKey] ?? "Unknown")
  );

  if (new Set(labels).size !== labels.length) {
    return fallback;
  }

  const data = result.rows.map((row) => {

    const point: Record<
      string,
      string | number | null
    > = {};

    point[xKey] = String(
      row[xKey] ?? "Unknown"
    );

    yKeys.forEach((key) => {

      point[key] = toNumeric(row[key]);

    });

    return point;

  });

  if (result.visualization === "pie") {

    if (
      data.length > 10 ||
      yKeys.length !== 1
    ) {
      return fallback;
    }

    const values = data.map(
      (row) => row[yKeys[0]]
    );

    if (
      values.some(
        (value) =>
          typeof value !== "number" ||
          value < 0
      ) ||
      !values.some(
        (value) =>
          typeof value === "number" &&
          value > 0
      )
    ) {
      return fallback;
    }
  }

  if (
    result.visualization === "bar" &&
    data.length > 50
  ) {
    return fallback;
  }

  if (
    result.visualization === "line" &&
    data.length > 365
  ) {
    return fallback;
  }

  return {
    type: result.visualization,
    xKey,
    yKeys,
    data,
  };
}
