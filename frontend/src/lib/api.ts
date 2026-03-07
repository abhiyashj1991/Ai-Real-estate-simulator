const API_BASE = "/api";

async function fetchAPI<T>(endpoint: string): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`);
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export async function getPincodeInfo(pincode: string) {
  return fetchAPI(`/pincode/${pincode}`);
}

export async function getPriceTrend(pincode: string) {
  return fetchAPI(`/price/trend/${pincode}`);
}

export async function comparePincodes(pincodes: string[]) {
  return fetchAPI(`/price/compare?pincodes=${pincodes.join(",")}`);
}

export async function getPropertyListings(pincode: string, city: string, type: string = "sale") {
  return fetchAPI(`/property/listings/${pincode}?city=${city}&listing_type=${type}`);
}

export async function getBuyVsRent(propertyPrice: number, monthlyRent: number) {
  return fetchAPI(
    `/property/buy-vs-rent?property_price=${propertyPrice}&monthly_rent=${monthlyRent}`
  );
}

export async function getCircleRate(pincode: string) {
  return fetchAPI(`/registry/circle-rate/${pincode}`);
}

export async function getRegistryTransactions(pincode: string) {
  return fetchAPI(`/registry/transactions/${pincode}`);
}

export async function getAreaActivity(pincode: string) {
  return fetchAPI(`/activity/score/${pincode}`);
}

export async function getDemandAnalysis(area: string, city: string) {
  return fetchAPI(`/activity/demand/${area}?city=${city}`);
}

export async function calculateEMI(loanAmount: number, rate: number, tenure: number) {
  return fetchAPI(
    `/calculator/emi?loan_amount=${loanAmount}&interest_rate=${rate}&tenure_years=${tenure}`
  );
}

export async function getFullCalculation(price: number, downPct: number, rate: number, tenure: number) {
  return fetchAPI(
    `/calculator/full-calculation?property_price=${price}&down_payment_pct=${downPct}&interest_rate=${rate}&tenure_years=${tenure}`
  );
}

export async function compareBanks(loanAmount: number, tenure: number) {
  return fetchAPI(`/calculator/compare-banks?loan_amount=${loanAmount}&tenure_years=${tenure}`);
}
