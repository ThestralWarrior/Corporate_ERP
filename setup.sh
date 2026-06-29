#!/usr/bin/env bash
set -e

echo ""
echo "========================================="
echo " College Faculty & Student Management"
echo " One-time setup"
echo "========================================="
echo ""

# ── Step 1: Python check ─────────────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "ERROR: python3 not found. Install Python 3.9+ and try again."
    exit 1
fi
echo "[1/4] Python found: $(python3 --version)"

# ── Step 2: Virtual environment + dependencies ───────────────────────────────
echo "[2/4] Creating virtual environment and installing dependencies..."
python3 -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt
.venv/bin/pip install --quiet "psycopg[binary]"
echo "      Done."

# ── Step 3: Collect credentials ──────────────────────────────────────────────
echo ""
echo "[3/4] Database configuration"
echo "      Press Enter to accept the default shown in [brackets]."
echo ""

read -p "      PostgreSQL host   [localhost]: " DB_HOST;  DB_HOST=${DB_HOST:-localhost}
read -p "      PostgreSQL port   [5432]:      " DB_PORT;  DB_PORT=${DB_PORT:-5432}
read -p "      App database name [employee_management]: " DB_NAME; DB_NAME=${DB_NAME:-employee_management}
read -p "      App database user [employee_admin]:      " DB_USER; DB_USER=${DB_USER:-employee_admin}

read -sp "      App database password [employee123]: " DB_PASSWORD; echo ""
DB_PASSWORD=${DB_PASSWORD:-employee123}

echo ""
echo "      The next password is for the PostgreSQL superuser (postgres)."
echo "      This is only used once to create the app user and database."
read -sp "      Postgres superuser password: " PG_PASSWORD; echo ""

# Write .env
cat > .env <<EOF
DB_NAME=${DB_NAME}
DB_USER=${DB_USER}
DB_PASSWORD=${DB_PASSWORD}
DB_HOST=${DB_HOST}
DB_PORT=${DB_PORT}
EOF
echo "      .env written."

# ── Step 4: Database setup ───────────────────────────────────────────────────
echo ""
echo "[4/4] Setting up database (tables + seed data)..."
DB_HOST="$DB_HOST" DB_PORT="$DB_PORT" DB_NAME="$DB_NAME" \
DB_USER="$DB_USER" DB_PASSWORD="$DB_PASSWORD" PG_PASSWORD="$PG_PASSWORD" \
.venv/bin/python db_setup.py

# ── Done ─────────────────────────────────────────────────────────────────────
echo ""
echo "========================================="
echo " Setup complete!"
echo ""
echo " Run the app with:"
echo "   .venv/bin/python -m streamlit run app.py"
echo "========================================="
echo ""
