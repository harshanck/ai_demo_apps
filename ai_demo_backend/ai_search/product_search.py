import sqlite3

SQLITE_DB = "ai_search/products.sqlite"
TABLE_NAME = "product"


def search_products(keyword: str, color: str | None = None, limit: int = 20):
    con = sqlite3.connect(SQLITE_DB)
    con.row_factory = sqlite3.Row
    try:
        cur = con.cursor()
        like_kw = f"%{keyword}%"

        query = f"""
            SELECT *
            FROM {TABLE_NAME}
            WHERE 
                (name LIKE ? OR
                brand LIKE ? OR
                description LIKE ? OR
                p_attributes LIKE ?)
        """
        params = [like_kw, like_kw, like_kw, like_kw]

        if color:
            query += " AND LOWER(colour) = LOWER(?)"
            params.append(color.strip())

        query += " LIMIT ?"
        params.append(limit)

        cur.execute(query, params)
        return [dict(row) for row in cur.fetchall()]
    finally:
        con.close()


def get_all_colours():
    con = sqlite3.connect(SQLITE_DB)
    try:
        cur = con.cursor()
        cur.execute("SELECT name FROM Colours")
        colours = [row[0] for row in cur.fetchall()]
        return colours
    finally:
        con.close()


def get_products_by_ids(ids: list[int]):
    if not ids:
        return []
    placeholders = ",".join("?" for _ in ids)
    query = f"SELECT * FROM {TABLE_NAME} WHERE p_id IN ({placeholders})"
    con = sqlite3.connect(SQLITE_DB)
    con.row_factory = sqlite3.Row
    try:
        cur = con.cursor()
        cur.execute(query, ids)
        return [dict(row) for row in cur.fetchall()]
    finally:
        con.close()


if __name__ == "__main__":
    print("Available colours:", get_all_colours())

    keyword = input("Enter keyword to search: ").strip()
    color = input("Enter color to filter (press Enter to skip): ").strip() or None

    results = search_products(keyword, color=color, limit=10)
    print(f"\nFound {len(results)} results:\n")

    for r in results:
        print(f"{r['p_id']} | {r['name']} | {r['brand']} | {r['colour']}")
