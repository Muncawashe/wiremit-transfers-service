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
      id: "b26f4f94-59c3-4c6d-b77e-fd163340b368", name: "Tendai Moyo",
      recipients: [
        { id: "21a51d63-e82a-42ad-afe1-a6eaffbed22e", name: "Nyasha Moyo" },
        { id: "8efaadcc-5cce-4c9e-ab1b-65b7683b2766", name: "Tatenda Moyo" },
      ],
    },
    {
      id: "4db49261-ef04-4cdc-a48e-9cd99d48e1e3", name: "Rudo Ncube",
      recipients: [{ id: "d0ab6092-e1b1-452b-8e47-b792992005d7", name: "Kudzai Ncube" }],
    },
    {
      id: "d6e64687-bf3f-4c92-8298-0b85dded71d0", name: "Tinotenda Chivhera",
      recipients: [
        { id: "246e7a55-0489-4889-9a65-2c73cc8519a6", name: "Tafadzwa Chivhera" },
        { id: "479facd1-a9fd-4bf5-96d2-a9440485ac00", name: "Simba Chivhera" },
      ],
    },
    { id: "b37ba5df-a9da-4b9b-ac88-f5a9a414e6b3", name: "Chipo Sibanda", recipients: [] },
  ],
};
