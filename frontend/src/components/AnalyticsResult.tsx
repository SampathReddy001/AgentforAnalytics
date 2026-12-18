
import { useState } from "react";

import type {
  AnalyticsResponse,
} from "../types/analytics";

import {
  resolveVisualization,
} from "../utils/visualizationResolver";

import AnalyticsChart from "./AnalyticsChart";

interface Props {
  result: AnalyticsResponse;
}

function formatValue(value: unknown): string {

  if (value === null || value === undefined) {
    return "—";
  }

  if (typeof value === "number") {
    return value.toLocaleString("en-US");
  }

  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  return String(value);
}

export default function AnalyticsResult({
  result,
}: Props) {

  const [showTable, setShowTable] =
    useState(false);

  const config = resolveVisualization(result);

  if (result.status !== "success") {

    return (

      <div className="analytics-notice">

        <p>
          {result.clarification ||
            result.error ||
            result.explanation ||
            "Unable to answer this question."}
        </p>

      </div>

    );
  }

  const singleValue =
    result.rows.length === 1 &&
    result.columns.length === 1;

  const hasChart = [
    "bar",
    "line",
    "pie",
  ].includes(config.type);

  return (

    <div className="analytics-result">

      {result.explanation && (
        <p>{result.explanation}</p>
      )}

      {result.rows.length === 0 ? (

        <p>No matching records found.</p>

      ) : singleValue ? (

        <div className="analytics-kpi">

          <span>
            {result.columns[0].replace(/_/g, " ")}
          </span>

          <strong>

            {formatValue(
              result.rows[0][result.columns[0]]
            )}

          </strong>

        </div>

      ) : (

        <>

          {hasChart && (

            <>

              <AnalyticsChart config={config} />

              <button
                className="visualization-toggle"
                onClick={() =>
                  setShowTable((previous) => !previous)
                }
              >

                {showTable
                  ? "Hide data table"
                  : "View data table"}

              </button>

            </>

          )}

          {(!hasChart || showTable) && (

            <div className="analytics-table-wrapper">

              <table className="analytics-table">

                <thead>

                  <tr>

                    {result.columns.map((column) => (

                      <th key={column}>
                        {column.replace(/_/g, " ")}
                      </th>

                    ))}

                  </tr>

                </thead>

                <tbody>

                  {result.rows.map((row, index) => (

                    <tr key={index}>

                      {result.columns.map((column) => (

                        <td key={column}>

                          {formatValue(row[column])}

                        </td>

                      ))}

                    </tr>

                  ))}

                </tbody>

              </table>

            </div>

          )}

        </>

      )}

      {result.truncated && (

        <p className="analytics-warning">

          Results limited to
          {" "}{result.row_count} rows.

        </p>

      )}

      {result.assumptions.length > 0 && (

        <details>

          <summary>Assumptions</summary>

          <ul>

            {result.assumptions.map((item, index) => (

              <li key={index}>{item}</li>

            ))}

          </ul>

        </details>

      )}

      {result.warnings.length > 0 && (

        <details>

          <summary>Query warnings</summary>

          <ul>

            {result.warnings.map((warning, index) => (

              <li key={index}>{warning}</li>

            ))}

          </ul>

        </details>

      )}

      {result.sql && (

        <details className="sql-details">

          <summary>View generated SQL</summary>

          <pre>
            <code>{result.sql}</code>
          </pre>

        </details>

      )}

      <div className="analytics-metadata">

        <span>Model: {result.model}</span>

        <span>
          Recommended: {result.visualization}
        </span>

        <span>
          Rendered: {
            singleValue ? "number" : config.type
          }
        </span>

        <span>Rows: {result.row_count}</span>

        <span>
          Total time:
          {" "}{result.total_time_seconds.toFixed(2)}s
        </span>

        <span>
          SQL execution:
          {" "}{
            (
              result.execution_time_seconds * 1000
            ).toFixed(1)
          }ms
        </span>

      </div>

    </div>

  );
}
