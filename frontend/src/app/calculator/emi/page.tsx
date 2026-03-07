"use client";

import EMICalculator from "@/components/EMICalculator";

export default function EMIPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Loan EMI Calculator</h1>
      <p className="text-gray-500 mb-8">
        Calculate your home loan EMI, total interest, and minimum income required.
      </p>
      <EMICalculator />

      <div className="mt-8 bg-white border border-gray-200 rounded-xl p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Bank Comparison</h3>
        <p className="text-sm text-gray-500 mb-4">Current home loan rates (indicative)</p>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-200">
              <th className="text-left py-2 text-gray-500">Bank</th>
              <th className="text-right py-2 text-gray-500">Rate</th>
              <th className="text-right py-2 text-gray-500">Max Tenure</th>
              <th className="text-right py-2 text-gray-500">Processing Fee</th>
            </tr>
          </thead>
          <tbody>
            {[
              { bank: "Bank of Baroda", rate: "8.40%", tenure: "30 yrs", fee: "0.25%" },
              { bank: "PNB", rate: "8.45%", tenure: "30 yrs", fee: "0.35%" },
              { bank: "SBI", rate: "8.50%", tenure: "30 yrs", fee: "0.35%" },
              { bank: "LIC Housing", rate: "8.50%", tenure: "30 yrs", fee: "0.50%" },
              { bank: "HDFC Bank", rate: "8.75%", tenure: "30 yrs", fee: "0.50%" },
              { bank: "ICICI Bank", rate: "8.75%", tenure: "30 yrs", fee: "0.50%" },
              { bank: "Axis Bank", rate: "8.85%", tenure: "30 yrs", fee: "1.00%" },
              { bank: "Kotak Mahindra", rate: "8.85%", tenure: "20 yrs", fee: "0.50%" },
            ].map((b) => (
              <tr key={b.bank} className="border-b border-gray-100">
                <td className="py-2 font-medium">{b.bank}</td>
                <td className="py-2 text-right">{b.rate}</td>
                <td className="py-2 text-right">{b.tenure}</td>
                <td className="py-2 text-right">{b.fee}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
