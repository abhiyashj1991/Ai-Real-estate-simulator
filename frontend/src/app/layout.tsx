import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Real Estate Simulator - India",
  description: "Micro-area real estate intelligence by pincode",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <nav className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <a href="/" className="text-xl font-bold text-blue-600">
              RealEstate AI
            </a>
            <div className="flex gap-6 text-sm">
              <a href="/" className="text-gray-600 hover:text-blue-600">Home</a>
              <a href="/calculator/emi" className="text-gray-600 hover:text-blue-600">EMI Calculator</a>
              <a href="/calculator/buy-vs-rent" className="text-gray-600 hover:text-blue-600">Buy vs Rent</a>
              <a href="/compare" className="text-gray-600 hover:text-blue-600">Compare Areas</a>
            </div>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
