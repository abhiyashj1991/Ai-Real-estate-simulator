"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import PriceChart from "@/components/PriceChart";
import ActivityScore from "@/components/ActivityScore";
import RegistryStats from "@/components/RegistryStats";
import PropertyList from "@/components/PropertyList";
import EMICalculator from "@/components/EMICalculator";
import BuyVsRentChart from "@/components/BuyVsRentChart";

export default function DashboardPage() {
  const { pincode } = useParams<{ pincode: string }>();
  const [pincodeInfo, setPincodeInfo] = useState<any>(null);
  const [priceTrend, setPriceTrend] = useState<any>(null);
  const [activity, setActivity] = useState<any>(null);
  const [registry, setRegistry] = useState<any>(null);
  const [listings, setListings] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!pincode) return;
    setLoading(true);

    const fetchAll = async () => {
      try {
        const [infoRes, priceRes, registryRes] = await Promise.allSettled([
          fetch(`/api/pincode/${pincode}`).then((r) => r.json()),
          fetch(`/api/price/trend/${pincode}`).then((r) => r.json()),
          fetch(`/api/registry/transactions/${pincode}`).then((r) => r.json()),
        ]);

        if (infoRes.status === "fulfilled") setPincodeInfo(infoRes.value);
        if (priceRes.status === "fulfilled" && !priceRes.value.error) setPriceTrend(priceRes.value);
        if (registryRes.status === "fulfilled" && !registryRes.value.error) setRegistry(registryRes.value);

        // Fetch activity and listings (depend on pincode info for city)
        const city = infoRes.status === "fulfilled" ? infoRes.value.city || infoRes.value.district : "";

        const [actRes, listRes] = await Promise.allSettled([
          fetch(`/api/activity/score/${pincode}`).then((r) => r.json()),
          city ? fetch(`/api/property/listings/${pincode}?city=${city}&listing_type=sale`).then((r) => r.json()) : Promise.resolve({ listings: [] }),
        ]);

        if (actRes.status === "fulfilled" && !actRes.value.error) setActivity(actRes.value);
        if (listRes.status === "fulfilled") setListings(listRes.value.listings || []);
      } catch (e) {
        console.error("Failed to fetch dashboard data:", e);
      } finally {
        setLoading(false);
      }
    };

    fetchAll();
  }, [pincode]);

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          {priceTrend?.area || pincodeInfo?.area_name || "Loading..."}
          {priceTrend?.city && `, ${priceTrend.city}`}
        </h1>
        <div className="text-gray-400 mt-1">Pincode: {pincode}</div>
        {pincodeInfo && (
          <div className="text-sm text-gray-500 mt-1">
            {pincodeInfo.district}, {pincodeInfo.state}
          </div>
        )}
      </div>

      {/* Quick Stats */}
      {priceTrend && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          <StatCard label="Current Price" value={`Rs. ${priceTrend.current_price_sqft?.toLocaleString("en-IN")}/sqft`} />
          <StatCard label="YoY Change" value={`${priceTrend.yoy_change_pct > 0 ? "+" : ""}${priceTrend.yoy_change_pct}%`}
            color={priceTrend.yoy_change_pct > 0 ? "text-green-600" : "text-red-600"} />
          <StatCard label="5Y CAGR" value={`${priceTrend.five_year_cagr_pct}%`} />
          <StatCard label="Trend" value={priceTrend.trend}
            color={priceTrend.trend === "RISING" ? "text-green-600" : "text-yellow-600"} />
          <StatCard label="Predicted Next Year" value={`Rs. ${priceTrend.predicted_next_year?.toLocaleString("en-IN")}`} />
        </div>
      )}

      {loading && (
        <div className="text-center py-12 text-gray-400">Loading dashboard data...</div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {priceTrend && (
          <PriceChart data={priceTrend.price_history} predicted={priceTrend.predicted_next_year} />
        )}
        {activity && (
          <ActivityScore score={activity.overall_score} details={activity.category_details} />
        )}
        {registry && <RegistryStats data={registry} />}
        <PropertyList listings={listings} loading={loading} />
      </div>

      {/* Calculators */}
      <div className="mt-8 space-y-6">
        <EMICalculator />
        <BuyVsRentChart />
      </div>
    </div>
  );
}

function StatCard({ label, value, color }: { label: string; value: string; color?: string }) {
  return (
    <div className="p-4 bg-white border border-gray-200 rounded-xl">
      <div className="text-xs text-gray-400">{label}</div>
      <div className={`text-lg font-bold ${color || "text-gray-900"}`}>{value}</div>
    </div>
  );
}
