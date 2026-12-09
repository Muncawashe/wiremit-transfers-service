-- Sample data; dates are relative to now
PRAGMA foreign_keys = ON;

INSERT INTO customers (id, full_name, email, created_at) VALUES
    ('b26f4f94-59c3-4c6d-b77e-fd163340b368', 'Tendai Moyo',    'tendaimoyo84@gmail.com',    datetime('now', '-90 days')),
    ('4db49261-ef04-4cdc-a48e-9cd99d48e1e3', 'Rudo Ncube',     'rudo.ncube@yahoo.com',     datetime('now', '-80 days')),
    ('d6e64687-bf3f-4c92-8298-0b85dded71d0', 'Tinotenda Chivhera', 'muncawashe@gmail.com',     datetime('now', '-70 days')),
    -- This customer has no transfers, for query (c)
    ('b37ba5df-a9da-4b9b-ac88-f5a9a414e6b3', 'Chipo Sibanda',  'chiposibanda.zw@gmail.com',  datetime('now', '-5 days'));

INSERT INTO recipients (id, customer_id, full_name, country, phone, created_at) VALUES
    ('21a51d63-e82a-42ad-afe1-a6eaffbed22e', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', 'Nyasha Moyo',     'ZW', '+263770000001', datetime('now', '-89 days')),
    ('8efaadcc-5cce-4c9e-ab1b-65b7683b2766', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', 'Tatenda Moyo',    'ZW', '+263770000002', datetime('now', '-88 days')),
    ('d0ab6092-e1b1-452b-8e47-b792992005d7', '4db49261-ef04-4cdc-a48e-9cd99d48e1e3', 'Kudzai Ncube',    'ZW', '+263770000003', datetime('now', '-79 days')),
    ('246e7a55-0489-4889-9a65-2c73cc8519a6', 'd6e64687-bf3f-4c92-8298-0b85dded71d0', 'Tafadzwa Chivhera',   'ZW', '+263770000004', datetime('now', '-69 days')),
    ('479facd1-a9fd-4bf5-96d2-a9440485ac00', 'd6e64687-bf3f-4c92-8298-0b85dded71d0', 'Simba Chivhera',      'ZA', '+27820000005',  datetime('now', '-68 days'));

-- Fees follow max(3% of amount, 2.00), rounded half up
INSERT INTO transfers (id, customer_id, recipient_id, amount_cents, fee_cents, total_cents, status, created_at) VALUES
    -- Tendai: this month
    ('963de5ed-e1ed-4c51-84cd-681102aec6c9', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', '21a51d63-e82a-42ad-afe1-a6eaffbed22e',  10000,  300,  10300, 'PAID',      datetime('now', '-6 hours')),
    ('b5131e18-fe7b-4698-afbf-53f2ccb19030', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', '8efaadcc-5cce-4c9e-ab1b-65b7683b2766',  25000,  750,  25750, 'PENDING',   datetime('now', '-3 hours')),
    ('d2b0b159-e95a-48e1-bb31-795b4e673f04', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', '21a51d63-e82a-42ad-afe1-a6eaffbed22e',   5000,  200,   5200, 'PENDING',   datetime('now', '-10 minutes')),
    ('c254d417-ace1-4db9-8b55-c482376d640b', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', '8efaadcc-5cce-4c9e-ab1b-65b7683b2766',  12345,  370,  12715, 'FAILED',    datetime('now', '-5 hours')),
    -- Tendai: older, previous months
    ('7419baad-1751-4245-bbf5-06113592c7de', 'b26f4f94-59c3-4c6d-b77e-fd163340b368', '21a51d63-e82a-42ad-afe1-a6eaffbed22e', 100000, 3000, 103000, 'PAID',      datetime('now', '-40 days')),
    -- Rudo: this month
    ('3a386a80-e3cc-460f-b329-8bf861a5dca8', '4db49261-ef04-4cdc-a48e-9cd99d48e1e3', 'd0ab6092-e1b1-452b-8e47-b792992005d7',  50000, 1500,  51500, 'PAID',      datetime('now', '-4 hours')),
    ('4fb5656b-e907-4fd4-9fff-a129acc6074d', '4db49261-ef04-4cdc-a48e-9cd99d48e1e3', 'd0ab6092-e1b1-452b-8e47-b792992005d7',   7550,  227,   7777, 'PENDING',   datetime('now', '-2 hours')),
    ('cdf75792-b289-4a61-97ee-299703238f4d', '4db49261-ef04-4cdc-a48e-9cd99d48e1e3', 'd0ab6092-e1b1-452b-8e47-b792992005d7',   1000,  200,   1200, 'CANCELLED', datetime('now', '-90 minutes')),
    -- Rudo: older
    ('e96d6583-64e8-4cb1-83b0-2619aa79404a', '4db49261-ef04-4cdc-a48e-9cd99d48e1e3', 'd0ab6092-e1b1-452b-8e47-b792992005d7',  20000,  600,  20600, 'PAID',      datetime('now', '-60 days')),
    -- Tinotenda: this month
    ('c5e0ff4b-6c86-436d-bd4a-615ac4e95f84', 'd6e64687-bf3f-4c92-8298-0b85dded71d0', '246e7a55-0489-4889-9a65-2c73cc8519a6',   6667,  200,   6867, 'PAID',      datetime('now', '-7 hours')),
    ('167b9307-425c-4627-8fa2-554f09452beb', 'd6e64687-bf3f-4c92-8298-0b85dded71d0', '479facd1-a9fd-4bf5-96d2-a9440485ac00',  30000,  900,  30900, 'PENDING',   datetime('now', '-30 minutes')),
    ('417994db-06f9-4437-92d1-0a6d9aa74e6f', 'd6e64687-bf3f-4c92-8298-0b85dded71d0', '246e7a55-0489-4889-9a65-2c73cc8519a6',   8000,  240,   8240, 'FAILED',    datetime('now', '-8 hours'));
