import html
from pathlib import Path


def generate_table(table_json: dict) -> str:
    base_dir = Path(__file__).resolve().parent
    template_path = base_dir / "table_template.html"

    if not template_path.is_file():
        raise FileNotFoundError(f"Template not found: {template_path}")

    template = template_path.read_text(encoding="utf-8")

    headers = table_json.get("headers", [])
    rows = table_json.get("rows", [])
    title = table_json.get("title", "")
    subtitle = table_json.get("subtitle", "")

    header_html = "\n".join(
        f'<th class="px-4 py-2 text-left text-sm font-semibold text-gray-700 dark:text-gray-200">{html.escape(str(h))}</th>'
        for h in headers
    )

    row_html = ""
    for row in rows:
        row_html += '<tr class="hover:bg-gray-50 dark:hover:bg-gray-800/50">\n'
        row_html += "\n".join(
            f'  <td class="px-4 py-2 text-sm text-gray-800 dark:text-gray-100">{html.escape(str(cell))}</td>'
            for cell in row
        )
        row_html += "\n</tr>\n"

    html_output = template
    html_output = html_output.replace("{{ table_title }}", html.escape(title))
    html_output = html_output.replace("{{ table_subtitle }}", html.escape(subtitle))
    html_output = html_output.replace("{{ table_headers }}", header_html.strip())
    html_output = html_output.replace("{{ table_rows }}", row_html.strip())

    return html_output
