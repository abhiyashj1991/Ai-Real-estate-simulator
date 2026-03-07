"use client";

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

interface QuarterData {
  year: number;
  quarter: string;
  units_sold: number;
  avg_price_sqft: number;
  total_value_cr: number;
}

interface RegistryStatsProps {
  data: {
    zone: string;
    current_avg_price_sqft: number;
    circle_rate_sqft: number;
    premium_over_circle_rate_pct: number;
    yoy_price_change_pct: number;
    yoy_volume_change_pct: number;
    trend: string;
    quarterly_data: QuarterData[];
  };
}

export default function RegistryStats({ data }: RegistryStatsProps) {
  const trendColor = data.trend === "RISING" ? "text-green-600" : data.trend === "STABLE" ? "text-yellow-600" : "text-red-600";

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6">
      <h3 className="font-semibold text-gray-900 mb-4">Registry & Transaction Data</h3>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div>
          <div className="text-xs text-gray-400">Avg Price/sqft</div>
          <div className="text-lg font-bold">Rs. {data.current_avg_price_sqft?.toLocaleString("en-IN")}</div>
        </div>
        <div>
          <div className="text-xs text-gray-400">Circle Rate</div>
          <div className="text-lg font-bold">Rs. {data.circle_rate_sqft?.toLocaleString("en-IN")}</div>
        </div>
        <div>
          <div className="text-xs text-gray-400">Price Change (YoY)</div>
          <div className={`text-lg font-bold ${data.yoy_price_change_pct > 0 ? "text-green-600" : "text-red-600"}`}>
            {data.yoy_price_change_pct > 0 ? "+" : ""}{data.yoy_price_change_pct}%
          </div>
        </div>
        <div>
          <div className="text-xs text-gray-400">Trend</div>
          <div className={`text-lg font-bold ${trendColor}`}>{data.trend}</div>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={250}>
        <BarChart data={data.quarterly_data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="quarter" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="units_sold" fill="#2563eb" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
      <div className="text-xs text-gray-400 mt-2 text-center">Units sold per quarter</div>
    </div>
  );
}
