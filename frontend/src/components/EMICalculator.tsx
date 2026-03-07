"use client";

import { useState } from "react";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from "recharts";

export default function EMICalculator() {
  const [price, setPrice] = useState(7500000);
  const [downPct, setDownPct] = useState(20);
  const [rate, setRate] = useState(8.5);
  const [tenure, setTenure] = useState(20);

  const loanAmount = price * (1 - downPct / 100);
  const monthlyRate = rate / 12 / 100;
  const months = tenure * 12;
  const emi = monthlyRate > 0
    ? (loanAmount * monthlyRate * Math.pow(1 + monthlyRate, months)) /
      (Math.pow(1 + monthlyRate, months) - 1)
    : loanAmount / months;
  const totalPayment = emi * months;
  const totalInterest = totalPayment - loanAmount;
  const downPayment = price * (downPct / 100);
  const stampDuty = price * 0.06;
  const upfrontCost = downPayment + stampDuty;

  const pieData = [
    { name: "Principal", value: Math.round(loanAmount) },
    { name: "Interest", value: Math.round(totalInterest) },
  ];
  const COLORS = ["#2563eb", "#f59e0b"];

  const fmt = (n: number) => `Rs. ${Math.round(n).toLocaleString("en-IN")}`;

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6">
      <h3 className="font-semibold text-gray-900 mb-6">Loan EMI Calculator</h3>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="space-y-5">
          <div>
            <label className="block text-sm text-gray-600 mb-1">Property Price</label>
            <input type="range" min={1000000} max={50000000} step={500000} value={price}
              onChange={(e) => setPrice(Number(e.target.value))} className="w-full" />
            <div className="text-sm font-medium">{fmt(price)}</div>
          </div>
          <div>
            <label className="block text-sm text-gray-600 mb-1">Down Payment: {downPct}%</label>
            <input type="range" min={10} max={50} step={5} value={downPct}
              onChange={(e) => setDownPct(Number(e.target.value))} className="w-full" />
            <div className="text-sm font-medium">{fmt(downPayment)}</div>
          </div>
          <div>
            <label className="block text-sm text-gray-600 mb-1">Interest Rate: {rate}%</label>
            <input type="range" min={6} max={14} step={0.1} value={rate}
              onChange={(e) => setRate(Number(e.target.value))} className="w-full" />
          </div>
          <div>
            <label className="block text-sm text-gray-600 mb-1">Tenure: {tenure} years</label>
            <input type="range" min={5} max={30} step={1} value={tenure}
              onChange={(e) => setTenure(Number(e.target.value))} className="w-full" />
          </div>
        </div>

        <div>
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="p-3 bg-blue-50 rounded-lg">
              <div className="text-xs text-gray-500">Monthly EMI</div>
              <div className="text-xl font-bold text-blue-600">{fmt(emi)}</div>
            </div>
            <div className="p-3 bg-yellow-50 rounded-lg">
              <div className="text-xs text-gray-500">Total Interest</div>
              <div className="text-xl font-bold text-yellow-600">{fmt(totalInterest)}</div>
            </div>
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="text-xs text-gray-500">Loan Amount</div>
              <div className="text-lg font-bold">{fmt(loanAmount)}</div>
            </div>
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="text-xs text-gray-500">Upfront Cost</div>
              <div className="text-lg font-bold">{fmt(upfrontCost)}</div>
            </div>
          </div>

          <ResponsiveContainer width="100%" height={180}>
            <PieChart>
              <Pie data={pieData} innerRadius={50} outerRadius={80} dataKey="value">
                {pieData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i]} />
                ))}
              </Pie>
              <Tooltip formatter={(v) => fmt(Number(v))} />
            </PieChart>
          </ResponsiveContainer>
          <div className="flex justify-center gap-6 text-xs">
            <span><span className="inline-block w-3 h-3 bg-blue-600 rounded mr-1" />Principal</span>
            <span><span className="inline-block w-3 h-3 bg-yellow-500 rounded mr-1" />Interest</span>
          </div>
        </div>
      </div>

      <div className="mt-4 text-sm text-gray-500">
        Min. monthly income required (EMI = 40% of income): <strong>{fmt(emi / 0.4)}</strong>
      </div>
    </div>
  );
}
