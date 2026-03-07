"use client";

import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

const PRESET_COMPARISONS = [
  { label: "Mumbai vs Bangalore", pincodes: ["400050", "560066"] },
  { label: "Hyderabad IT Hubs", pincodes: ["500081", "500084"] },
  { label: "Gurgaon vs Noida", pincodes: ["122002", "201301"] },
  { label: "Pune IT Corridor", pincodes: ["411045", "411042", "411033"] },
  { label: "Pune Premium", pincodes: ["411006", "411004", "411014"] },
  { label: "Pune Baner Belt", pincodes: ["411021", "411057", "411032", "411052"] },
  { label: "Pune Affordable", pincodes: ["412207", "411060", "411041", "412308"] },
  { label: "Pune PCMC", pincodes: ["411018", "411019", "411035", "411044"] },
  { label: "Indore Premium", pincodes: ["452003", "452002", "452013"] },
  { label: "Indore Growth Hubs", pincodes: ["452012", "452009", "452010"] },
  { label: "Indore Affordable", pincodes: ["452007", "453555", "452015", "453771"] },
  { label: "Pune vs Indore", pincodes: ["411021", "411045", "452009", "452012"] },
];

export default function ComparePage() {
  const [pincodes, setPincodes] = useState("");
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleCompare = async (codes?: string[]) => {
    const list = codes || pincodes.split(",").map((s) => s.trim()).filter(Boolean);
    if (list.length < 2) return;

    setLoading(true);
    try {
      const res = await fetch(`/api/price/compare?pincodes=${list.join(",")}`);
      const result = await res.json();
      setData(result);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const fmt = (n: number) => `Rs. ${n.toLocaleString("en-IN")}`;

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Compare Areas</h1>
      <p className="text-gray-500 mb-8">Compare price trends across different pincodes.</p>

      <div className="flex gap-3 mb-6">
        <input
          type="text"
          placeholder="Enter pincodes (comma-separated): 560066, 560103"
          value={pincodes}
          onChange={(e) => setPincodes(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleCompare()}
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button onClick={() => handleCompare()} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
          Compare
        </button>
      </div>

      <div className="flex gap-2 mb-8 flex-wrap">
        {PRESET_COMPARISONS.map((p) => (
          <button key={p.label} onClick={() => { setPincodes(p.pincodes.join(", ")); handleCompare(p.pincodes); }}
            className="px-3 py-1.5 text-xs border border-gray-200 rounded-full hover:border-blue-400">
            {p.label}
          </button>
        ))}
      </div>

      {loading && <div className="text-gray-400 py-8 text-center">Loading comparison...</div>}

      {data?.comparison && (
        <>
          <div className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
            <h3 className="font-semibold text-gray-900 mb-4">Price Comparison</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={data.comparison}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="area" />
                <YAxis tickFormatter={(v) => `${(v / 1000).toFixed(0)}K`} />
                <Tooltip formatter={(v) => fmt(Number(v))} />
                <Legend />
                <Bar dataKey="current_price_sqft" name="Current Price/sqft" fill="#2563eb" radius={[4, 4, 0, 0]} />
                <Bar dataKey="circle_rate_sqft" name="Circle Rate/sqft" fill="#94a3b8" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="bg-white border border-gray-200 rounded-xl p-6">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-2">Area</th>
                  <th className="text-right py-2">Price/sqft</th>
                  <th className="text-right py-2">YoY Change</th>
                  <th className="text-right py-2">5Y CAGR</th>
                  <th className="text-right py-2">Trend</th>
                </tr>
              </thead>
              <tbody>
                {data.comparison.map((row: any) => (
                  <tr key={row.pincode} className="border-b border-gray-100">
                    <td className="py-2">
                      <div className="font-medium">{row.area}, {row.city}</div>
                      <div className="text-xs text-gray-400">{row.pincode}</div>
                    </td>
                    <td className="py-2 text-right font-medium">{fmt(row.current_price_sqft)}</td>
                    <td className={`py-2 text-right ${row.yoy_change_pct > 0 ? "text-green-600" : "text-red-600"}`}>
                      {row.yoy_change_pct > 0 ? "+" : ""}{row.yoy_change_pct}%
                    </td>
                    <td className="py-2 text-right">{row.five_year_cagr_pct}%</td>
                    <td className={`py-2 text-right font-medium ${row.trend === "RISING" ? "text-green-600" : "text-yellow-600"}`}>
                      {row.trend}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
