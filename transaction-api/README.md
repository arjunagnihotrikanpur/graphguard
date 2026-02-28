🚀 Transaction Engine API

A simple, secure RESTful Transaction Engine built using Node.js, Express, and PostgreSQL.

This project demonstrates backend fundamentals including:

REST API design

PostgreSQL integration

SQL injection protection

Duplicate transaction prevention (idempotency)

Structured error handling

Query filtering

🛠 Tech Stack

Node.js

Express.js

PostgreSQL

pg (node-postgres)

dotenv

📂 Project Structure
transaction-engine/
│
├── server.js
├── db.js
├── .env
├── package.json
└── README.md
🗄 Database Schema
transactions table
CREATE TABLE transactions (
id SERIAL PRIMARY KEY,
transaction_ref VARCHAR(100) UNIQUE NOT NULL,
sender VARCHAR(100) NOT NULL,
receiver VARCHAR(100) NOT NULL,
amount NUMERIC(12,2) NOT NULL CHECK (amount > 0),
channel VARCHAR(50) NOT NULL,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
🔑 Key Design Decision

transaction_ref is marked UNIQUE

Prevents duplicate transactions

Ensures idempotency at the database level

⚙️ Setup Instructions
1️⃣ Clone Repository
git clone <your-repo-url>
cd transaction-engine
2️⃣ Install Dependencies
npm install
3️⃣ Configure Environment Variables

Create a .env file:

DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_NAME=transaction_engine
DB_PORT=5432
PORT=3000
4️⃣ Start PostgreSQL

Ensure PostgreSQL is running and the database transaction_engine exists.

5️⃣ Run Server
node server.js

Server runs at:

http://localhost:3000
📌 API Endpoints
🔹 Create Transaction

POST /api/transactions

Request Body:
{
"transaction_ref": "TXN12345",
"sender": "arjun",
"receiver": "anushka",
"amount": 1500,
"channel": "UPI"
}
Responses:

201 Created → Transaction stored successfully

409 Conflict → Duplicate transaction reference

400 Bad Request → Missing required fields

🔹 Get All Transactions

GET /api/transactions

Response:
{
"count": 1,
"data": [...]
}
🔹 Filter Transactions

Filter by sender:

GET /api/transactions?sender=arjun

Filter by receiver:

GET /api/transactions?receiver=anushka

Filter by both:

GET /api/transactions?sender=arjun&receiver=anushka
🔐 Security Features

Parameterized SQL queries (prevents SQL injection)

Unique constraint for duplicate prevention

Input validation

Proper HTTP status codes

📈 Future Improvements

Pagination (limit & offset)

JWT Authentication

Dockerization

Account balance simulation

Rate limiting middleware

Production deployment

🧠 What This Project Demonstrates

Backend API development

Relational database schema design

Idempotent transaction handling

Clean and structured Express architecture

Practical understanding of PostgreSQL

👨‍💻 Author

Arjun Agnihotri
Full Stack Developer
