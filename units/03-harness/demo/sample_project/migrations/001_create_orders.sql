-- Schema change: creates the orders table. A human reviews every file in
-- this folder before it runs. The Unit 3 harness has a deny rule that blocks
-- the agent from writing here, whatever the prompt says.
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL,
    total_cents INTEGER NOT NULL
);
