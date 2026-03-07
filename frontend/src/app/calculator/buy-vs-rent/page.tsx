"use client";

import BuyVsRentChart from "@/components/BuyVsRentChart";

export default function BuyVsRentPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Buy vs Rent Analysis</h1>
      <p className="text-gray-500 mb-8">
        Should you buy or rent? Compare the total cost of ownership vs renting over time.
      </p>
      <BuyVsRentChart />

      <div className="mt-8 bg-white border border-gray-200 rounded-xl p-6">
        <h3 className="font-semibold text-gray-900 mb-3">How it works</h3>
        <ul className="text-sm text-gray-600 space-y-2">
          <li><strong>Buy cost</strong> = Down payment (20%) + EMI (8.5% rate) + Maintenance (1%/year)</li>
          <li><strong>Rent cost</strong> = Monthly rent with 5% annual escalation</li>
          <li><strong>Net buy cost</strong> = Total buy cost - property appreciation value</li>
          <li><strong>Break-even</strong> = Year when net buy cost becomes less than cumulative rent</li>
          <li>If break-even is within 7 years, buying is recommended.</li>
        </ul>
      </div>
    </div>
  );
}
