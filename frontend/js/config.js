// Single place for API paths and demo data
window.APP_CONFIG = {
  API_BASE: "/v1",
  PATHS: {
    health: "/health",
    transfers: "/transfers",
    cancel: (id) => `/transfers/${encodeURIComponent(id)}/cancel`,
    customerTransfers: (id) => `/customers/${encodeURIComponent(id)}/transfers`,
  },
  STATUSES: ["PENDING", "PAID", "FAILED", "CANCELLED"],
  // Preview only; mirrors backend config, server is authoritative
  FEE_RATE_PERCENT: 3,
  MIN_FEE_CENTS: 200,
  // No customer endpoint yet, so mirror db/seed.sql
  CUSTOMERS: [
    {
      id: "11111111-1111-4111-8111-111111111111", name: "Tendai Moyo",
      recipients: [
        { id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1", name: "Nyasha Moyo" },
        { id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2", name: "Tatenda Moyo" },
      ],
    },
    {
      id: "22222222-2222-4222-8222-222222222222", name: "Rudo Ncube",
      recipients: [{ id: "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1", name: "Kudzai Ncube" }],
    },
    {
      id: "33333333-3333-4333-8333-333333333333", name: "Farai Dube",
      recipients: [
        { id: "cccccccc-cccc-4ccc-8ccc-ccccccccccc1", name: "Tafadzwa Dube" },
        { id: "cccccccc-cccc-4ccc-8ccc-ccccccccccc2", name: "Simba Dube" },
      ],
    },
    { id: "44444444-4444-4444-8444-444444444444", name: "Chipo Sibanda", recipients: [] },
  ],
};
