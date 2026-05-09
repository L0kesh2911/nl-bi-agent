# Natural Language BI Agent

AI-powered business intelligence agent that converts natural language queries to SQL, enabling non-technical users to analyze data through conversational interface.

## Project Status: In Development

**Target completion:** April 20, 2026  
**Current phase:** Day 1 - Foundation Setup

## Overview

This project allows business users to query databases using plain English and automatically receive:
- SQL query (with transparency)
- Results displayed as table
- Appropriate visualization (auto-generated chart)
- Natural language explanation

## Tech Stack

- **LLM:** Google Gemini API (free tier)
- **Database:** SQLite
- **Web Framework:** Streamlit
- **Visualization:** Plotly
- **Language:** Python 3.9+

## Database Schema

**CloudCart Analytics** - E-commerce SaaS platform

- **customers** (10,000 rows): customer_id, customer_name, email, segment, signup_date, country, city, status, lifetime_value
- **products** (500 rows): product_id, product_name, category, price, cost, stock_quantity, supplier
- **orders** (50,000 rows): order_id, customer_id, order_date, total_amount, status, payment_method, shipping_country
- **order_items** (100,000 rows): item_id, order_id, product_id, quantity, unit_price, discount

## Setup Instructions

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Create database

```bash
python src/create_database.py
```

### 3. Generate sample data

```bash
python src/generate_data.py
```

### 4. Verify setup

```bash
python src/test_database.py
```

## Example Business Queries

- "What were our top 5 products last month?"
- "Show me sales trend for past 6 months"
- "Which customers haven't purchased in 90 days?"
- "What is our revenue by country?"
- "Which product category has the highest profit margin?"

## Project Structure

```
nl-bi-agent/
├── data/
│   └── cloudcart.db          # SQLite database
├── src/
│   ├── create_database.py     # Database schema creation
│   ├── generate_data.py       # Sample data generation
│   └── test_database.py       # Database verification
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Development Roadmap

### Week 1: Core Functionality
- [x] Day 1-2: Database setup with sample data
- [ ] Day 3-4: Text-to-SQL engine with Gemini
- [ ] Day 5-6: Query validation and execution
- [ ] Day 7: Basic Streamlit UI

### Week 2: Polish & Deploy
- [ ] Day 8-9: Visualization engine
- [ ] Day 10-11: UI/UX polish
- [ ] Day 12: Testing and validation
- [ ] Day 13: Deployment to Streamlit Cloud

## Target Metrics

- **SQL Accuracy:** 85-90% on common business queries
- **Response Time:** <5 seconds
- **Query Types Supported:** 50+ different patterns

## Author

Lokesh Thodkar  
MS Information Systems, Northeastern University  
[GitHub](https://github.com/L0kesh2911)
