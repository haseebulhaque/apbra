"""Compile a typed, single-source report design into editable Power BI files."""

import base64
import csv
import io
import json
import re
import zipfile

from receipt import Denied, require


IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9 ]{0,63}", re.ASCII)
INTEGER = re.compile(r"-?(?:0|[1-9][0-9]{0,14})", re.ASCII)
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
REPORT = "item/report/definition/"
CHARTS = {
    "card": ("card", "2.13.0", ("Values",)),
    "stacked_column": ("columnChart", "2.5.0", ("Category", "Series", "Y")),
    "matrix": ("pivotTable", "2.9.0", ("Rows", "Columns", "Values")),
}


def fields(value, *names):
    require(isinstance(value, dict) and value.keys() == set(names))


def identifier(value):
    require(isinstance(value, str) and IDENTIFIER.fullmatch(value) and value == value.strip())
    return value


def parse_source(source, columns):
    require(0 < len(source) <= 200_000)
    stream = io.StringIO(source.decode("utf-8-sig"), newline="")
    rows = csv.reader(stream, strict=True)
    require(next(rows, None) == list(columns))
    result = []
    for row in rows:
        require(len(result) < 10_000 and len(row) == len(columns))
        values = []
        for text, kind in zip(row, columns.values(), strict=True):
            if kind == "integer":
                require(INTEGER.fullmatch(text))
                values.append(text)
            else:
                require(len(text) <= 4096 and "\0" not in text)
                encoded = base64.b64encode(text.encode()).decode()
                values.append(f'Text.FromBinary(Binary.FromText("{encoded}", BinaryEncoding.Base64))')
        result.append("{" + ", ".join(values) + "}")
    require(result)
    return result


def schema(name, schema_version, /, **values):
    return {"$schema": f"{SCHEMA}{name}/{schema_version}/schema.json", **values}


def projection(table, field, *, measure=False):
    kind = "Measure" if measure else "Column"
    return {
        "field": {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": field}},
        "queryRef": f"{table}.{field}",
        "nativeQueryRef": field,
    }


def validate_design(design):
    fields(design, "title", "table", "columns", "measure", "visuals")
    table = identifier(design["table"])
    title = design["title"]
    require(isinstance(title, str) and 0 < len(title.strip()) <= 128)
    require(all(ord(char) >= 32 for char in title))
    require(isinstance(design["columns"], list) and 1 <= len(design["columns"]) <= 32)
    columns = {}
    names = set()
    for column in design["columns"]:
        fields(column, "name", "type")
        name = identifier(column["name"])
        require(name.casefold() not in names and column["type"] in ("text", "integer"))
        names.add(name.casefold())
        columns[name] = column["type"]

    measure = design["measure"]
    fields(measure, "name", "sum")
    measure_name = identifier(measure["name"])
    require(measure_name.casefold() not in names and columns.get(identifier(measure["sum"])) == "integer")
    require(isinstance(design["visuals"], list) and 1 <= len(design["visuals"]) <= 6)
    return table, columns, measure


def model_definition(table, columns, measure, rows):
    schema_type = {"text": "text", "integer": "number"}
    model_type = {"text": "string", "integer": "int64"}
    column_types = ", ".join(f'#"{name}" = {schema_type[kind]}' for name, kind in columns.items())
    m = "#table(type table [" + column_types + "], {" + ",\n".join(rows) + "})"
    integer_types = ", ".join(f'{{"{name}", Int64.Type}}' for name, kind in columns.items() if kind == "integer")
    if integer_types:
        m = f"Table.TransformColumnTypes({m}, {{{integer_types}}})"
    return {
        "name": "Model", "compatibilityLevel": 1606,
        "model": {"culture": "en-US", "tables": [{
            "name": table,
            "columns": [{"name": name, "sourceColumn": name, "dataType": model_type[kind],
                         "summarizeBy": "none"} for name, kind in columns.items()],
            "measures": [{"name": measure["name"], "expression": f"SUM('{table}'[{measure['sum']}])",
                          "formatString": "0"}],
            "partitions": [{"name": table, "mode": "import",
                            "source": {"type": "m", "expression": m.splitlines()}}],
        }]},
    }


def build_visual(visual, index, table, columns, measure):
    fields(visual, "kind", "categories")
    kind = visual["kind"]
    require(isinstance(kind, str) and kind in CHARTS)
    visual_type, version, roles = CHARTS[kind]
    categories = visual["categories"]
    require(isinstance(categories, list) and len(categories) == len(roles) - 1)
    dimensions = [identifier(value) for value in categories]
    require(len(set(dimensions)) == len(dimensions) and all(value in columns for value in dimensions))
    projections = [projection(table, field) for field in dimensions]
    projections.append(projection(table, measure["name"], measure=True))
    state = {role: {"projections": [value]} for role, value in zip(roles, projections, strict=True)}
    return schema(
        REPORT + "visualContainer", version, name=f"visual{index:02d}",
        position={"x": 24 + index % 2 * 632, "y": 24 + index // 2 * 348, "z": index * 100,
                  "width": 600, "height": 324, "tabOrder": index},
        visual={"visualType": visual_type, "query": {"queryState": state}},
    )


def compile_report(source, design, maximum_bytes):
    """Validate the design, embed the admitted data and emit a deterministic ZIP."""
    table, columns, measure = validate_design(design)
    try:
        rows = parse_source(source, columns)
    except (csv.Error, UnicodeError) as error:
        raise Denied("Invalid CSV") from error
    report = "Report.Report"
    semantic = "Report.SemanticModel"
    pages = f"{report}/definition/pages"
    entries = {
        "Report.pbip": schema("pbip/pbipProperties", "1.0.0", version="1.0",
                              artifacts=[{"report": {"path": report}}]),
        f"{report}/definition.pbir": schema("item/report/definitionProperties", "2.0.0", version="4.0",
                                            datasetReference={"byPath": {"path": "../" + semantic}}),
        f"{report}/definition/version.json": schema(REPORT + "versionMetadata", "1.0.0", version="2.0.0"),
        f"{report}/definition/report.json": schema(
            REPORT + "report", "3.3.0",
            themeCollection={"baseTheme": {
                "name": "CY24SU10", "type": "SharedResources",
                "reportVersionAtImport": {"visual": "1.8.96", "report": "2.0.96", "page": "1.3.96"},
            }},
            resourcePackages=[{"name": "SharedResources", "type": "SharedResources",
                               "items": [{"name": "CY24SU10", "type": "BaseTheme",
                                          "path": "BaseThemes/CY24SU10.json"}]}],
        ),
        f"{pages}/pages.json": schema(REPORT + "pagesMetadata", "1.1.0", pageOrder=["reportPage"],
                                     activePageName="reportPage"),
        f"{pages}/reportPage/page.json": schema(
            REPORT + "page", "2.1.0", name="reportPage", displayName=design["title"], displayOption="FitToPage",
            width=1280, height=max(720, 24 + ((len(design["visuals"]) + 1) // 2) * 348),
        ),
        f"{semantic}/definition.pbism": schema("item/semanticModel/definitionProperties", "1.0.0",
                                              version="4.0", settings={}),
        f"{semantic}/model.bim": model_definition(table, columns, measure, rows),
    }
    for index, visual in enumerate(design["visuals"]):
        node = build_visual(visual, index, table, columns, measure)
        entries[f"{pages}/reportPage/visuals/{node['name']}/visual.json"] = node

    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for path, document in sorted(entries.items()):
            archive.writestr(zipfile.ZipInfo(path), json.dumps(document, ensure_ascii=True, allow_nan=False),
                             compress_type=zipfile.ZIP_DEFLATED)
    content = output.getvalue()
    require(0 < len(content) <= maximum_bytes)
    return content
