-- Fake sample data; dates are relative to now
PRAGMA foreign_keys = ON;

INSERT INTO customers (id, full_name, email, created_at) VALUES
    ('11111111-1111-4111-8111-111111111111', 'Tendai Moyo',    'tendai.moyo@example.com',    datetime('now', '-90 days')),
    ('22222222-2222-4222-8222-222222222222', 'Rudo Ncube',     'rudo.ncube@example.com',     datetime('now', '-80 days')),
    ('33333333-3333-4333-8333-333333333333', 'Farai Dube',     'farai.dube@example.com',     datetime('now', '-70 days')),
    -- This customer has no transfers, for query (c)
    ('44444444-4444-4444-8444-444444444444', 'Chipo Sibanda',  'chipo.sibanda@example.com',  datetime('now', '-5 days'));

INSERT INTO recipients (id, customer_id, full_name, country, phone, created_at) VALUES
    ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1', '11111111-1111-4111-8111-111111111111', 'Nyasha Moyo',     'ZW', '+263770000001', datetime('now', '-89 days')),
    ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2', '11111111-1111-4111-8111-111111111111', 'Tatenda Moyo',    'ZW', '+263770000002', datetime('now', '-88 days')),
    ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1', '22222222-2222-4222-8222-222222222222', 'Kudzai Ncube',    'ZW', '+263770000003', datetime('now', '-79 days')),
    ('cccccccc-cccc-4ccc-8ccc-ccccccccccc1', '33333333-3333-4333-8333-333333333333', 'Tafadzwa Dube',   'ZW', '+263770000004', datetime('now', '-69 days')),
    ('cccccccc-cccc-4ccc-8ccc-ccccccccccc2', '33333333-3333-4333-8333-333333333333', 'Simba Dube',      'ZA', '+27820000005',  datetime('now', '-68 days'));

-- Fees follow max(3% of amount, 2.00), rounded half up
INSERT INTO transfers (id, customer_id, recipient_id, amount_cents, fee_cents, total_cents, status, created_at) VALUES
    -- Tendai: this month
    ('10000000-0000-4000-8000-000000000001', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1',  10000,  300,  10300, 'PAID',      datetime('now', '-6 hours')),
    ('10000000-0000-4000-8000-000000000002', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2',  25000,  750,  25750, 'PENDING',   datetime('now', '-3 hours')),
    ('10000000-0000-4000-8000-000000000003', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1',   5000,  200,   5200, 'PENDING',   datetime('now', '-10 minutes')),
    ('10000000-0000-4000-8000-000000000004', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2',  12345,  370,  12715, 'FAILED',    datetime('now', '-5 hours')),
    -- Tendai: older, previous months
    ('10000000-0000-4000-8000-000000000005', '11111111-1111-4111-8111-111111111111', 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1', 100000, 3000, 103000, 'PAID',      datetime('now', '-40 days')),
    -- Rudo: this month
    ('10000000-0000-4000-8000-000000000006', '22222222-2222-4222-8222-222222222222', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1',  50000, 1500,  51500, 'PAID',      datetime('now', '-4 hours')),
    ('10000000-0000-4000-8000-000000000007', '22222222-2222-4222-8222-222222222222', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1',   7550,  227,   7777, 'PENDING',   datetime('now', '-2 hours')),
    ('10000000-0000-4000-8000-000000000008', '22222222-2222-4222-8222-222222222222', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1',   1000,  200,   1200, 'CANCELLED', datetime('now', '-90 minutes')),
    -- Rudo: older
    ('10000000-0000-4000-8000-000000000009', '22222222-2222-4222-8222-222222222222', 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1',  20000,  600,  20600, 'PAID',      datetime('now', '-60 days')),
    -- Farai: this month
    ('10000000-0000-4000-8000-000000000010', '33333333-3333-4333-8333-333333333333', 'cccccccc-cccc-4ccc-8ccc-ccccccccccc1',   6667,  200,   6867, 'PAID',      datetime('now', '-7 hours')),
    ('10000000-0000-4000-8000-000000000011', '33333333-3333-4333-8333-333333333333', 'cccccccc-cccc-4ccc-8ccc-ccccccccccc2',  30000,  900,  30900, 'PENDING',   datetime('now', '-30 minutes')),
    ('10000000-0000-4000-8000-000000000012', '33333333-3333-4333-8333-333333333333', 'cccccccc-cccc-4ccc-8ccc-ccccccccccc1',   8000,  240,   8240, 'FAILED',    datetime('now', '-8 hours'));
