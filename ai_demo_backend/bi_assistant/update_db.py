import sqlite3
import sys
from datetime import datetime, timedelta

def shift_invoice_dates(db_path: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("SELECT MAX(julianday(InvoiceDate)) FROM Invoice")
    max_jd = cur.fetchone()[0]
    if max_jd is None:
        conn.close()
        return

    target_date = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")
    cur.execute("SELECT julianday(?)", (target_date,))
    target_jd = cur.fetchone()[0]

    delta = target_jd - max_jd

    cur.execute(
        "UPDATE Invoice SET InvoiceDate = datetime(julianday(InvoiceDate) + ?)",
        (delta,),
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    shift_invoice_dates(sys.argv[1])
