"use client";

interface ActivityScoreProps {
  score: number;
  details: Record<string, { count: number; benchmark: number; score_contribution: number }>;
}

export default function ActivityScore({ score, details }: ActivityScoreProps) {
  const getColor = (s: number) => (s >= 70 ? "text-green-600" : s >= 40 ? "text-yellow-600" : "text-red-600");
  const getBg = (s: number) => (s >= 70 ? "bg-green-500" : s >= 40 ? "bg-yellow-500" : "bg-red-500");

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6">
      <h3 className="font-semibold text-gray-900 mb-4">Area Activity Score</h3>
      <div className="flex items-center gap-4 mb-6">
        <div className={`text-4xl font-bold ${getColor(score)}`}>{score}</div>
        <div className="text-sm text-gray-500">/100</div>
        <div className="flex-1 h-3 bg-gray-100 rounded-full overflow-hidden">
          <div className={`h-full ${getBg(score)} rounded-full`} style={{ width: `${score}%` }} />
        </div>
      </div>
      <div className="space-y-3">
        {Object.entries(details).map(([label, info]) => (
          <div key={label} className="flex items-center justify-between text-sm">
            <span className="text-gray-600">{label}</span>
            <div className="flex items-center gap-3">
              <span className="text-gray-900 font-medium">{info.count}</span>
              <div className="w-24 h-2 bg-gray-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-blue-500 rounded-full"
                  style={{ width: `${Math.min((info.count / info.benchmark) * 100, 100)}%` }}
                />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
