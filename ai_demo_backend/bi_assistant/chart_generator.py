from pathlib import Path
import json
import html


def generate_chart(chart_json: dict) -> str:
    base_dir = Path(__file__).resolve().parent
    template_path = base_dir / "chart_template.html"

    if not template_path.is_file():
        raise FileNotFoundError(f"Template not found: {template_path}")

    template = template_path.read_text(encoding="utf-8")

    palette = [
        "#FF8223",
        "#FFCA5D",
        "#D27A17",
        "#FFAD00",
        "#D05C0E",
        "#8FB3FF",
        "#8BC34A",
        "#CBA67D",
    ]

    raw_type = chart_json.get("type", "bar")
    title = chart_json.get("title", "")
    subtitle = chart_json.get("subtitle", "")
    labels = chart_json.get("labels", [])
    datasets_in = chart_json.get("datasets", [])
    theme = (chart_json.get("theme") or "system").lower()
    if theme not in {"light", "dark", "system"}:
        theme = "system"

    pie_like = raw_type in ["pie", "doughnut", "donut", "donut_chart", "polar_area"]
    bar_line_like = raw_type in [
        "bar",
        "grouped_bar",
        "stacked_bar",
        "horizontal_bar",
        "line",
        "area",
    ]
    cartesian_misc = raw_type in ["radar"]
    scatter_like = raw_type in ["scatter", "bubble"]
    plugin_passthrough = raw_type in [
        "heatmap",
        "matrix",
        "histogram",
        "waterfall",
        "funnel",
        "gauge",
        "treemap",
        "sunburst",
        "box_plot",
        "violin",
    ]

    js_datasets = []
    for i, ds in enumerate(datasets_in):
        label = ds.get("label", f"Dataset {i + 1}")
        data = ds.get("data", [])

        if pie_like:
            colors = ds.get("colors")
            if not colors:
                n = len(data) if isinstance(data, list) else len(labels)
                colors = [palette[j % len(palette)] for j in range(n)]
            js_datasets.append({"label": label, "data": data, "backgroundColor": colors})
            continue

        if bar_line_like or cartesian_misc:
            color = ds.get("color") or palette[i % len(palette)]
            base = {"label": label, "data": data, "backgroundColor": color}
            if raw_type in ["line", "area"]:
                base.setdefault("tension", 0)
                base.setdefault("borderColor", color)
                base.setdefault("pointRadius", 2)
                if raw_type == "area":
                    base.setdefault("fill", True)
            js_datasets.append(base)
            continue

        if scatter_like:
            color = ds.get("color") or palette[i % len(palette)]
            js_datasets.append({"label": label, "data": data, "backgroundColor": color})
            continue

        if plugin_passthrough:
            color = ds.get("color") or palette[i % len(palette)]
            base = {"label": label, "data": data}
            if raw_type in ["box_plot", "violin"]:
                base["borderColor"] = ds.get("borderColor", color)
                base["backgroundColor"] = ds.get("backgroundColor", color)
            elif raw_type in ["heatmap", "matrix"]:
                base["backgroundColor"] = ds.get("backgroundColor", color)
            elif raw_type in ["histogram", "waterfall", "funnel", "gauge", "treemap", "sunburst"]:
                base["backgroundColor"] = ds.get("backgroundColor", color)
                for k in ["tree", "key", "groups", "labels", "value", "edges", "borderColor"]:
                    if k in ds:
                        base[k] = ds[k]
            js_datasets.append(base)
            continue

        color = ds.get("color") or palette[i % len(palette)]
        js_datasets.append({"label": label, "data": data, "backgroundColor": color})

    plugin_map = {
        "heatmap": ["https://cdn.jsdelivr.net/npm/chartjs-chart-matrix@3"],
        "matrix": ["https://cdn.jsdelivr.net/npm/chartjs-chart-matrix@3"],
        "histogram": ["https://cdn.jsdelivr.net/npm/chartjs-chart-histogram@4"],
        "waterfall": ["https://cdn.jsdelivr.net/npm/chartjs-chart-waterfall@3"],
        "funnel": ["https://cdn.jsdelivr.net/npm/chartjs-chart-funnel@4"],
        "gauge": ["https://cdn.jsdelivr.net/npm/chartjs-chart-gauge@3"],
        "treemap": ["https://cdn.jsdelivr.net/npm/chartjs-chart-treemap@2"],
        "sunburst": ["https://cdn.jsdelivr.net/npm/chartjs-chart-sunburst@3"],
        "box_plot": ["https://cdn.jsdelivr.net/npm/chartjs-chart-box-and-violin-plot@4"],
        "violin": ["https://cdn.jsdelivr.net/npm/chartjs-chart-box-and-violin-plot@4"],
    }

    urls = plugin_map.get(raw_type, [])
    plugin_scripts = "\n    ".join([f'<script src="{u}"></script>' for u in urls])

    html_out = template
    html_out = html_out.replace("{{ plugin_scripts }}", plugin_scripts)
    html_out = html_out.replace("{{ type }}", raw_type)
    html_out = html_out.replace("{{ chart_title }}", html.escape(title))
    html_out = html_out.replace("{{ chart_subtitle }}", html.escape(subtitle))
    html_out = html_out.replace("{{ labels }}", json.dumps(labels))
    html_out = html_out.replace("{{ datasets }}", json.dumps(js_datasets))
    html_out = html_out.replace("{{ theme }}", theme)
    return html_out
