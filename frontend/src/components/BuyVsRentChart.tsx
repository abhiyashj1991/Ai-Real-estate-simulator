"use client";

import { useState } from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

export default function BuyVsRentChart() {
  const [price, setPrice] = useState(7500000);
  const [rent, setRent] = useState(25000);
  const [appreciation, setAppreciation] = useState(5);
  const [years] = useState(20);

  // Buy vs Rent calculation
  const downPayment = price * 0.2;
  const loanAmount = price * 0.8;
  const monthlyRate = 0.085 / 12;
  const months = years * 12;
  const emi = (loanAmount * monthlyRate * Math.pow(1 + monthlyRate, months)) /
    (Math.pow(1 + monthlyRate, months) - 1);

  const data = [];
  let cumBuy = downPayment;
  let cumRent = 0;
  let propValue = price;
  let curRent = rent;

  for (let y = 1; y <= years; y++) {
    cumBuy += emi * 12 + propValue * 0.01;
    cumRent += curRent * 12;
    propValue *= 1 + appreciation / 100;
    curRent *= 1.05;

    data.push({
      year: y,
      "Net Buy Cost": Math.round(cumBuy - propValue),
      "Rent Cost": Math.round(cumRent),
    });
  }

  const breakeven = data.findIndex((d) => d["Net Buy Cost"] < d["Rent Cost"]);
  const recommendation = breakeven >= 0 && breakeven <= 6 ? "BUY" : "RENT";

  const fmt = (n: number) => `Rs. ${Math.round(n).toLocaleString("en-IN")}`;

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6">
      <h3 className="font-semibold text-gray-900 mb-6">Buy vs Rent Analysis</h3>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div>
          <label className="block text-sm text-gray-600 mb-1">Property Price</label>
          <input type="range" min={2000000} max={50000000} step={500000} value={price}
            onChange={(e) => setPrice(Number(e.target.value))} className="w-full" />
          <div className="text-sm font-medium">{fmt(price)}</div>
        </div>
        <div>
          <label className="block text-sm text-gray-600 mb-1">Monthly Rent</label>
          <input type="range" min={5000} max={200000} step={1000} value={rent}
            onChange={(e) => setRent(Number(e.target.value))} className="w-full" />
          <div className="text-sm font-medium">{fmt(rent)}</div>
        </div>
        <div>
          <label className="block text-sm text-gray-600 mb-1">Appreciation: {appreciation}%</label>
          <input type="range" min={0} max={15} step={0.5} value={appreciation}
            onChange={(e) => setAppreciation(Number(e.target.value))} className="w-full" />
        </div>
      </div>

      <div className="flex gap-4 mb-6">
        <div className={`px-4 py-2 rounded-lg font-bold text-lg ${recommendation === "BUY" ? "bg-green-100 text-green-700" : "bg-yellow-100 text-yellow-700"}`}>
          Recommendation: {recommendation}
        </div>
        {breakeven >= 0 && (
          <div className="px-4 py-2 bg-gray-100 rounded-lg text-sm text-gray-600">
            Break-even in <strong>{breakeven + 1} years</strong>
          </div>
        )}
      </div>

      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="year" label={{ value: "Years", position: "bottom" }} />
          <YAxis tickFormatter={(v) => `${(v / 100000).toFixed(0)}L`} />
          <Tooltip formatter={(v) => fmt(Number(v))} />
          <Legend />
          <Line type="monotone" dataKey="Net Buy Cost" stroke="#2563eb" strokeWidth={2} />
          <Line type="monotone" dataKey="Rent Cost" stroke="#ef4444" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
