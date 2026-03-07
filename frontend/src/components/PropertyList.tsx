"use client";

interface Property {
  title: string;
  price: number | null;
  size_sqft: number | null;
  price_per_sqft: number | null;
  property_type: string;
  bedrooms: number | null;
  bathrooms?: number | null;
  furnishing?: string | null;
  floor_info?: string | null;
  listing_type: string;
  address?: string;
  source: string;
  source_url?: string;
}

interface PropertyListProps {
  listings: Property[];
  loading?: boolean;
}

const SOURCE_COLORS: Record<string, string> = {
  "99acres": "bg-green-100 text-green-700",
  magicbricks: "bg-red-100 text-red-700",
  "housing.com": "bg-blue-100 text-blue-700",
  nobroker: "bg-yellow-100 text-yellow-700",
  squareyards: "bg-purple-100 text-purple-700",
};

const FURNISH: Record<string, string> = {
  fully_furnished: "Furnished",
  semi_furnished: "Semi-Furnished",
  unfurnished: "Unfurnished",
};

export default function PropertyList({ listings, loading }: PropertyListProps) {
  const fmt = (n: number | null) => n ? `Rs. ${Math.round(n).toLocaleString("en-IN")}` : "N/A";

  if (loading) {
    return (
      <div className="bg-white border border-gray-200 rounded-xl p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Property Listings</h3>
        <div className="text-gray-400 text-sm">Loading from 5 sources...</div>
      </div>
    );
  }

  const srcCounts: Record<string, number> = {};
  listings.forEach((l) => { srcCounts[l.source] = (srcCounts[l.source] || 0) + 1; });

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-gray-900">Property Listings ({listings.length})</h3>
        {Object.keys(srcCounts).length > 0 && (
          <div className="flex gap-1.5 flex-wrap">
            {Object.entries(srcCounts).map(([src, count]) => (
              <span key={src} className={`text-xs px-2 py-0.5 rounded-full ${SOURCE_COLORS[src] || "bg-gray-100 text-gray-600"}`}>
                {src} ({count})
              </span>
            ))}
          </div>
        )}
      </div>
      {listings.length === 0 ? (
        <div className="text-gray-400 text-sm">No listings found. Try a different pincode or check back later.</div>
      ) : (
        <div className="space-y-3 max-h-[500px] overflow-y-auto">
          {listings.slice(0, 20).map((p, i) => (
            <div key={i} className="p-3 bg-gray-50 rounded-lg">
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-medium text-gray-900 line-clamp-1">
                    {p.source_url ? (
                      <a href={p.source_url} target="_blank" rel="noopener noreferrer" className="hover:text-blue-600">{p.title}</a>
                    ) : p.title}
                  </div>
                  <div className="flex flex-wrap gap-1.5 mt-1.5">
                    {p.bedrooms && <span className="text-xs bg-gray-200 text-gray-700 px-1.5 py-0.5 rounded">{p.bedrooms} BHK</span>}
                    {p.bathrooms && <span className="text-xs bg-gray-200 text-gray-700 px-1.5 py-0.5 rounded">{p.bathrooms} Bath</span>}
                    <span className="text-xs bg-gray-200 text-gray-700 px-1.5 py-0.5 rounded">{p.property_type}</span>
                    {p.size_sqft && <span className="text-xs bg-gray-200 text-gray-700 px-1.5 py-0.5 rounded">{p.size_sqft} sqft</span>}
                    {p.furnishing && FURNISH[p.furnishing] && <span className="text-xs bg-gray-200 text-gray-700 px-1.5 py-0.5 rounded">{FURNISH[p.furnishing]}</span>}
                    {p.floor_info && <span className="text-xs bg-gray-200 text-gray-700 px-1.5 py-0.5 rounded">{p.floor_info}</span>}
                    <span className={`text-xs px-1.5 py-0.5 rounded ${SOURCE_COLORS[p.source] || "bg-gray-200 text-gray-600"}`}>{p.source}</span>
                  </div>
                  {p.address && <div className="text-xs text-gray-400 mt-1">{p.address}</div>}
                </div>
                <div className="text-right ml-3 shrink-0">
                  <div className="text-sm font-bold text-blue-600">{fmt(p.price)}</div>
                  {p.price_per_sqft && <div className="text-xs text-gray-400">{fmt(p.price_per_sqft)}/sqft</div>}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
