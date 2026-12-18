
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import type {
  ChartConfig,
} from "../utils/visualizationResolver";

interface Props {
  config: ChartConfig;
}

const COLORS = [
  "#2563eb",
  "#10b981",
  "#f59e0b",
  "#8b5cf6",
  "#ef4444",
  "#06b6d4",
  "#ec4899",
  "#64748b",
];

function formatLabel(label: string) {

  return label.replace(/_/g, " ");

}

export default function AnalyticsChart({
  config,
}: Props) {

  const {
    type,
    xKey,
    yKeys,
    data,
  } = config;

  if (
    !["bar", "line", "pie"].includes(type)
  ) {
    return null;
  }

  return (

    <div className="analytics-chart">

      <h3>
        {yKeys.map(formatLabel).join(" / ")}
      </h3>

      <ResponsiveContainer
        width="100%"
        height={340}
      >

        {type === "bar" ? (

          <BarChart
            data={data}
            margin={{
              top: 10,
              right: 20,
              left: 10,
              bottom: 60,
            }}
          >

            <CartesianGrid
              strokeDasharray="3 3"
            />

            <XAxis
              dataKey={xKey}
              angle={-35}
              textAnchor="end"
              interval={0}
              height={80}
              tick={{ fontSize: 11 }}
            />

            <YAxis />

            <Tooltip />

            <Legend />

            {yKeys.map((key, index) => (

              <Bar
                key={key}
                dataKey={key}
                name={formatLabel(key)}
                fill={
                  COLORS[index % COLORS.length]
                }
                radius={[4, 4, 0, 0]}
              />

            ))}

          </BarChart>

        ) : type === "line" ? (

          <LineChart
            data={data}
            margin={{
              top: 10,
              right: 20,
              left: 10,
              bottom: 20,
            }}
          >

            <CartesianGrid
              strokeDasharray="3 3"
            />

            <XAxis
              dataKey={xKey}
              tick={{ fontSize: 11 }}
            />

            <YAxis />

            <Tooltip />

            <Legend />

            {yKeys.map((key, index) => (

              <Line
                key={key}
                type="linear"
                dataKey={key}
                name={formatLabel(key)}
                stroke={
                  COLORS[index % COLORS.length]
                }
                strokeWidth={2}
                dot={data.length <= 30}
                connectNulls={false}
              />

            ))}

          </LineChart>

        ) : (

          <PieChart>

            <Pie
              data={data}
              dataKey={yKeys[0]}
              nameKey={xKey}
              cx="50%"
              cy="45%"
              outerRadius="75%"
              label
            >

              {data.map((_, index) => (

                <Cell
                  key={index}
                  fill={
                    COLORS[index % COLORS.length]
                  }
                />

              ))}

            </Pie>

            <Tooltip />

            <Legend />

          </PieChart>

        )}

      </ResponsiveContainer>

    </div>

  );
}
