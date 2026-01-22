import sqlite3
import pandas as pd
from decimal import Decimal, InvalidOperation

CSV_PATH = "Fashion Dataset.csv"
SQLITE_DB = "products.sqlite"
TABLE_NAME = "product"

REQUIRED_COLUMNS = [
    "p_id",
    "name",
    "price",
    "colour",
    "brand",
    "img",
    "ratingCount",
    "avg_rating",
    "description",
    "p_attributes",
]

CREATE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    p_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price REAL,
    colour TEXT,
    brand TEXT,
    img TEXT,
    ratingCount INTEGER,
    avg_rating REAL,
    description TEXT,
    p_attributes TEXT
);
"""

INSERT_SQL = f"""
INSERT INTO {TABLE_NAME}
(p_id, name, price, colour, brand, img, ratingCount, avg_rating, description, p_attributes)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(p_id) DO UPDATE SET
    name=excluded.name,
    price=excluded.price,
    colour=excluded.colour,
    brand=excluded.brand,
    img=excluded.img,
    ratingCount=excluded.ratingCount,
    avg_rating=excluded.avg_rating,
    description=excluded.description,
    p_attributes=excluded.p_attributes;
"""

CREATE_BRANDS_SQL = """
CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
"""

CREATE_COLOURS_SQL = """
CREATE TABLE IF NOT EXISTS colours (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
"""

INSERT_SINGLE_VALUE_SQL = "INSERT OR IGNORE INTO {table} (name) VALUES (?);"

def to_int_pid(v):
    if pd.isna(v):
        return None
    s = str(v).strip().replace(",", "")
    try:
        n = Decimal(s)
        return int(n)
    except (InvalidOperation, ValueError):
        return None

def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    df.columns = [c.strip() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    df = df[REQUIRED_COLUMNS].copy()
    df["p_id"] = df["p_id"].apply(to_int_pid)
    df = df[df["p_id"].notna()].copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["ratingCount"] = pd.to_numeric(df["ratingCount"], errors="coerce").astype("Int64")
    df["avg_rating"] = pd.to_numeric(df["avg_rating"], errors="coerce")
    df = df.fillna({c: "" for c in ["colour","brand","img","description","p_attributes","name"]})
    df["ratingCount"] = df["ratingCount"].astype(object).where(df["ratingCount"].notna(), None)
    return df

def ensure_table(con: sqlite3.Connection):
    cur = con.cursor()
    cur.execute(f"PRAGMA table_info({TABLE_NAME})")
    cols = [r[1:3] for r in cur.fetchall()]
    if cols:
        types = {name.lower(): typ.upper() for _, name, typ in [(None, c[0], c[1]) for c in cols]}
        if types.get("p_id","") != "INTEGER":
            cur.execute(f"DROP TABLE IF EXISTS {TABLE_NAME}")
    cur.execute(CREATE_TABLE_SQL)
    cur.execute(CREATE_BRANDS_SQL)
    cur.execute(CREATE_COLOURS_SQL)
    con.commit()

def save_to_sqlite(df: pd.DataFrame):
    con = sqlite3.connect(SQLITE_DB)
    try:
        ensure_table(con)
        cur = con.cursor()

        rows = [
            (
                int(r["p_id"]),
                str(r["name"]),
                float(r["price"]) if pd.notna(r["price"]) else None,
                str(r["colour"]),
                str(r["brand"]),
                str(r["img"]),
                int(r["ratingCount"]) if pd.notna(r["ratingCount"]) else None,
                float(r["avg_rating"]) if pd.notna(r["avg_rating"]) else None,
                str(r["description"]),
                str(r["p_attributes"]),
            )
            for _, r in df.iterrows()
        ]
        cur.executemany(INSERT_SQL, rows)

        for brand in df["brand"].unique():
            if brand.strip():
                cur.execute(INSERT_SINGLE_VALUE_SQL.format(table="brands"), (brand.strip(),))

        for colour in df["colour"].unique():
            if colour.strip():
                cur.execute(INSERT_SINGLE_VALUE_SQL.format(table="colours"), (colour.strip(),))

        con.commit()
    finally:
        con.close()

if __name__ == "__main__":
    df = load_csv(CSV_PATH)
    save_to_sqlite(df)
    print(f"{len(df)} rows saved to {SQLITE_DB}.{TABLE_NAME}")
    print("✅ brands and colours tables created with unique values.")
