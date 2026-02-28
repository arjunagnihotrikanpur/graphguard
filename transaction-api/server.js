const express = require("express");
const pool = require("./db");

const app = express();
const PORT = 3000;

app.use(express.json());

app.post("/api/transactions", async (req, res) => {
  try {
    const { transaction_ref, sender, receiver, amount, channel } = req.body;

    if (!transaction_ref || !sender || !receiver || !amount || !channel) {
      return res.status(400).json({ error: "All fields required" });
    }

    const query = `
      INSERT INTO transactions 
      (transaction_ref, sender, receiver, amount, channel)
      VALUES ($1, $2, $3, $4, $5)
      RETURNING *;
    `;

    const values = [transaction_ref, sender, receiver, amount, channel];

    const result = await pool.query(query, values);

    res.status(201).json({
      message: "Transaction created",
      data: result.rows[0],
    });
  } catch (err) {
    // Duplicate transaction error
    if (err.code === "23505") {
      return res.status(409).json({
        error: "Duplicate transaction reference",
      });
    }

    console.error(err);
    res.status(500).json({ error: "Transaction failed" });
  }
});

app.get("/api/transactions", async (req, res) => {
  try {
    const { sender, receiver } = req.query;

    let query = "SELECT * FROM transactions";
    let values = [];

    if (sender) {
      query += " WHERE sender = $1";
      values.push(sender);
    }

    if (receiver) {
      if (sender) {
        query += " AND receiver = $2";
      } else {
        query += " WHERE receiver = $1";
      }
      values.push(receiver);
    }

    query += " ORDER BY created_at DESC";

    const result = await pool.query(query, values);

    res.json({
      count: result.rows.length,
      data: result.rows,
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: "Failed to fetch transactions" });
  }
});

app.get("/api/transactions/recent", async (req, res) => {
  try {
    let { minutes } = req.query;

    // Default to 5 minutes if not provided
    minutes = parseInt(minutes) || 5;

    if (minutes <= 0) {
      return res.status(400).json({ error: "Minutes must be positive" });
    }

    const query = `
      SELECT *
      FROM transactions
      WHERE created_at >= NOW() - ($1 * INTERVAL '1 minute')
      ORDER BY created_at DESC;
    `;

    const result = await pool.query(query, [minutes]);

    res.json({
      time_window_minutes: minutes,
      count: result.rows.length,
      data: result.rows,
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: "Failed to fetch recent transactions" });
  }
});

app.get("/api/transactions/incoming/:account", async (req, res) => {
  try {
    const { account } = req.params;

    const query = `
      SELECT *
      FROM transactions
      WHERE receiver = $1
      ORDER BY created_at DESC;
    `;

    const result = await pool.query(query, [account]);

    res.json({
      account,
      type: "incoming",
      count: result.rows.length,
      data: result.rows,
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: "Failed to fetch incoming transactions" });
  }
});

app.get("/api/transactions/outgoing/:account", async (req, res) => {
  try {
    const { account } = req.params;

    const query = `
      SELECT *
      FROM transactions
      WHERE sender = $1
      ORDER BY created_at DESC;
    `;

    const result = await pool.query(query, [account]);

    res.json({
      account,
      type: "outgoing",
      count: result.rows.length,
      data: result.rows,
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: "Failed to fetch outgoing transactions" });
  }
});

app.delete("/api/transactions", async (req, res) => {
  try {
    await pool.query("DELETE FROM transactions");

    res.status(200).json({
      message: "All transactions deleted successfully",
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({
      error: "Failed to delete transactions",
    });
  }
});

app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});
