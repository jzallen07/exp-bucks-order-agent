# Starbucks AI Order Agent ☕

An autonomous Starbucks barista AI agent built with LangGraph and Chainlit. This agent helps customers place drink orders through natural conversation, with full state persistence via PostgreSQL.

## Features

- **Natural Conversation**: Chat with a friendly AI barista to place your order
- **Full Menu Support**: Lattes, cappuccinos, cold brews, frappuccinos, and more
- **Customizations**: Milk options, syrups, sweeteners, and toppings
- **Order Persistence**: Orders are saved to PostgreSQL
- **Conversation Memory**: State persistence across messages via LangGraph checkpointing

## Tech Stack

- **Python 3.13** with UV package manager
- **LangGraph** for agent orchestration
- **LangChain** + OpenAI GPT-5-nano for LLM
- **Chainlit** for the chat interface
- **PostgreSQL** for state and order persistence
- **SQLAlchemy** (async) for database operations
- **Pydantic** for data validation

## Prerequisites

- Python 3.13+
- [UV](https://docs.astral.sh/uv/) package manager
- Docker and Docker Compose
- OpenAI API key

## Quick Start

### 1. Clone and Setup

```bash
cd bucks-order-agent

# Install UV if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
make install
```

### 2. Configure Environment

Create a `.env` file with your OpenAI API key:

```bash
make env
# Then edit .env with your actual API key
```

Or manually create `.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql+asyncpg://agent:agent_password@localhost:5432/starbucks_agent
CHECKPOINT_DB_URL=postgresql://agent:agent_password@localhost:5432/starbucks_agent
```

### 3. Start Everything

```bash
make up
```

This starts PostgreSQL and the Chainlit app. Available at `http://localhost:8000`

### 4. Stop Everything

```bash
make down
```

## Makefile Commands

```
Setup & Installation:
  make install     Install Python dependencies with UV
  make env         Create .env file from template

Service Management:
  make up          Start all services (PostgreSQL + Chainlit app)
  make down        Stop all services and clean up
  make start       Start services in background
  make stop        Stop all services (keep data)
  make restart     Restart all services

Development:
  make app         Run Chainlit app only (assumes DB is running)
  make db          Start PostgreSQL only
  make logs        Follow Chainlit app logs

Database:
  make db-shell    Open PostgreSQL shell
  make db-orders   View all orders in database
  make db-reset    Reset database (delete all data)

Utilities:
  make check       Verify all imports and dependencies
  make clean       Remove Python cache files
```

## Project Structure

```
bucks-order-agent/
├── app.py                   # Chainlit entry point
├── docker-compose.yml       # PostgreSQL container config
├── pyproject.toml           # Project dependencies
├── agent/
│   ├── graph.py             # LangGraph workflow
│   ├── tools.py             # Agent tools (create_order)
│   ├── checkpointer.py      # PostgreSQL checkpointer
│   └── prompts.py           # System prompts
├── schemas/
│   └── drink.py             # Pydantic models
├── models/
│   └── order.py             # SQLAlchemy models
└── db/
    └── session.py           # Database session management
```

## Available Drinks

| Drink Type | Sizes | Milk Options | Syrups |
|------------|-------|--------------|--------|
| Latte | Tall, Grande, Venti, Trenta | Whole, 2%, Nonfat, Oat, Almond, Soy, Coconut | Vanilla, Caramel, Hazelnut, Mocha, Pumpkin Spice, Peppermint, Cinnamon Dolce |
| Cappuccino | | | |
| Cold Brew | | | |
| Frappuccino | | | |
| Americano | | | |
| Espresso | | | |
| Mocha | | | |
| Macchiato | | | |

## Example Conversation

```
User: Hi, I'd like to order a coffee
Barista: Welcome! I'd be happy to help you with that. What type of drink would you like?
         We have lattes, cappuccinos, cold brew, frappuccinos, and more!

User: I'll have a vanilla latte with oat milk
Barista: Great choice! What size would you like? We have tall, grande, venti, or trenta.

User: Grande please
Barista: Perfect! So that's a grande oat milk vanilla latte. Would you like any toppings
         like whipped cream or caramel drizzle? Or should I place this order for you?

User: That's all, place the order
Barista: Order created successfully! Your grande oat milk vanilla latte will be ready shortly!
```

## Development

### Running Tests

```bash
uv run pytest
```

### Database Management

View orders in PostgreSQL:

```bash
docker exec -it bucks-agent-db psql -U agent -d starbucks_agent -c "SELECT * FROM orders;"
```

### Stopping the Database

```bash
docker-compose down
```

To also remove the data volume:

```bash
docker-compose down -v
```

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Chainlit UI   │────▶│  LangGraph Agent │────▶│  OpenAI GPT-5.2 │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌──────────────┐
                        │  PostgreSQL  │
                        │  - Orders    │
                        │  - Checkpts  │
                        └──────────────┘
```

## License

MIT

