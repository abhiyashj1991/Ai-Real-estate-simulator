"use client";

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

interface PriceChartProps {
  data: { year: number; price_sqft: number }[];
  predicted?: number;
}

export default function PriceChart({ data, predicted }: PriceChartProps) {
  const chartData = [...data];
  if (predicted) {
    const lastYear = data[data.length - 1]?.year || 2025;
    chartData.push({ year: lastYear + 1, price_sqft: predicted });
  }

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6">
      <h3 className="font-semibold text-gray-900 mb-4">Price Trend (per sq.ft)</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="year" />
          <YAxis tickFormatter={(v) => `${(v / 1000).toFixed(0)}K`} />
          <Tooltip formatter={(v) => [`Rs. ${Number(v).toLocaleString("en-IN")}`, "Price/sqft"]} />
          <Line
            type="monotone"
            dataKey="price_sqft"
            stroke="#2563eb"
            strokeWidth={2}
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
