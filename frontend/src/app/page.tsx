"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const POPULAR_AREAS = [
  { pincode: "400050", label: "Bandra West, Mumbai" },
  { pincode: "560066", label: "Whitefield, Bangalore" },
  { pincode: "500081", label: "Gachibowli, Hyderabad" },
  { pincode: "122002", label: "DLF Phase, Gurgaon" },
  { pincode: "600097", label: "Sholinganallur, Chennai" },
  { pincode: "411045", label: "Hinjewadi, Pune" },
  { pincode: "411021", label: "Baner, Pune" },
  { pincode: "411038", label: "Kothrud, Pune" },
  { pincode: "411014", label: "Viman Nagar, Pune" },
  { pincode: "411006", label: "Koregaon Park, Pune" },
  { pincode: "452009", label: "Vijay Nagar, Indore" },
  { pincode: "452003", label: "Sapna Sangeeta, Indore" },
  { pincode: "452012", label: "Super Corridor, Indore" },
  { pincode: "452010", label: "Scheme 78, Indore" },
  { pincode: "452002", label: "MG Road, Indore" },
];

export default function Home() {
  const [pincode, setPincode] = useState("");
  const router = useRouter();

  const handleSearch = () => {
    if (pincode.length === 6) {
      router.push(`/dashboard/${pincode}`);
    }
  };

  return (
    <div className="flex flex-col items-center pt-16">
      <h1 className="text-4xl font-bold text-gray-900 mb-4">
        India Real Estate Simulator
      </h1>
      <p className="text-lg text-gray-500 mb-10 text-center max-w-xl">
        Enter a pincode to explore property prices, area trends, footfall activity,
        registry data, and loan calculations.
      </p>

      <div className="flex gap-3 mb-12 w-full max-w-md">
        <input
          type="text"
          maxLength={6}
          placeholder="Enter 6-digit Pincode"
          value={pincode}
          onChange={(e) => setPincode(e.target.value.replace(/\D/g, ""))}
          onKeyDown={(e) => e.key === "Enter" && handleSearch()}
          className="flex-1 px-4 py-3 border border-gray-300 rounded-lg text-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={handleSearch}
          disabled={pincode.length !== 6}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg text-lg font-medium hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
        >
          Explore
        </button>
      </div>

      <div className="w-full max-w-2xl">
        <h2 className="text-sm font-semibold text-gray-400 uppercase mb-4">Popular Areas</h2>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {POPULAR_AREAS.map((area) => (
            <button
              key={area.pincode}
              onClick={() => router.push(`/dashboard/${area.pincode}`)}
              className="p-3 bg-white border border-gray-200 rounded-lg text-left hover:border-blue-400 hover:shadow-sm transition"
            >
              <div className="text-sm font-medium text-gray-900">{area.label}</div>
              <div className="text-xs text-gray-400">{area.pincode}</div>
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-16 w-full max-w-3xl">
        <div className="p-6 bg-white border border-gray-200 rounded-xl">
          <h3 className="font-semibold text-gray-900 mb-2">Price Intelligence</h3>
          <p className="text-sm text-gray-500">
            Current prices, historical trends, CAGR, and AI predictions for any micro-area.
          </p>
        </div>
        <div className="p-6 bg-white border border-gray-200 rounded-xl">
          <h3 className="font-semibold text-gray-900 mb-2">Area Activity Score</h3>
          <p className="text-sm text-gray-500">
            Livability index based on restaurants, transit, hospitals, schools, and more.
          </p>
        </div>
        <div className="p-6 bg-white border border-gray-200 rounded-xl">
          <h3 className="font-semibold text-gray-900 mb-2">Registry Data</h3>
          <p className="text-sm text-gray-500">
            Real transaction volumes, government circle rates, and market trends.
          </p>
        </div>
      </div>
    </div>
  );
}
