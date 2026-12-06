"""Verified Olist preparation. Only the per-role CSV views reach workers."""
import csv
import hashlib
import json
import shutil
import sqlite3
import tempfile
import uuid
import zipfile
from contextlib import ExitStack, closing
from datetime import datetime, timezone
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "config/olist-views.json"
ROLES = ("customer", "logistics", "commercial")
SOURCE = "https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rows(stack, path):
    return csv.reader(stack.enter_context(path.open(encoding="utf-8-sig", newline="")), strict=True)


def validate_archive(raw, policy):
    files = {s["file"] for s in policy.values()}
    if {p.name for p in raw.glob("*.csv")} != files:
        raise ValueError("Raw CSV inventory differs from the frozen schema")
    hashes = {}
    with zipfile.ZipFile(raw / "olist.zip") as archive:
        if sorted(archive.namelist()) != sorted(files):
            raise ValueError("Unexpected archive inventory")
        for name in sorted(files):
            hashes[name] = digest(raw / name)
            with archive.open(name) as member:
                if hashlib.file_digest(member, "sha256").hexdigest() != hashes[name]:
                    raise ValueError(f"Original differs from ZIP member: {name}")
    return hashes


def project(table, spec, raw, views, db):
    name, columns = spec["file"], spec["columns"]
    allocations = spec["roles"]
    if set().union(*allocations.values()) != set(columns) or not set(allocations) <= set(ROLES):
        raise ValueError(f"Incomplete or invalid allocation: {table}")
    db.execute(f"CREATE TABLE {table} ({','.join(columns)})")
    blanks = dict.fromkeys(columns, 0)
    count = 0
    with ExitStack() as stack:
        source = rows(stack, raw / name)
        if next(source) != columns:
            raise ValueError(f"Schema drift: {name}")
        writers = []
        for role, fields in allocations.items():
            f = stack.enter_context((views / role / name).open("x", newline="", encoding="utf-8"))
            writer = csv.writer(f)
            writer.writerow(fields)
            writers.append((writer, [columns.index(field) for field in fields]))
        batch = []
        insert = f"INSERT INTO {table} VALUES ({','.join('?' for _ in columns)})"
        for count, row in enumerate(source, 1):
            if len(row) != len(columns):
                raise ValueError(f"Malformed record {count} in {name}")
            for col, value in zip(columns, row):
                if not value.strip():
                    blanks[col] += 1
            for writer, indexes in writers:
                writer.writerow([row[i] for i in indexes])
            batch.append(row)
            if len(batch) == 4096:
                db.executemany(insert, batch)
                batch.clear()
        db.executemany(insert, batch)
    shutil.copyfile(raw / name, views / "full" / name)
    print(f"{table}: {count} input -> {count} per projection; role column selection only")
    return {"rows": count, "blank_fields": blanks, "role_columns": allocations}


def verify_views(policy, raw, views):
    """Check all cells including shared keys, row order, repeated rows and blanks."""
    for role in (*ROLES, "full"):
        expected = {s["file"] for s in policy.values() if role == "full" or role in s["roles"]}
        if {p.name for p in (views / role).iterdir()} != expected:
            raise ValueError(f"Unexpected file inventory for {role}")
    for spec in policy.values():
        name = spec["file"]
        if digest(raw / name) != digest(views / "full" / name):
            raise ValueError(f"Baseline copy differs: {name}")
        with ExitStack() as stack:
            source = rows(stack, raw / name)
            header = next(source)
            readers, indexes = [], []
            for role, fields in spec["roles"].items():
                reader = rows(stack, views / role / name)
                if next(reader) != fields:
                    raise ValueError(f"Unexpected columns for {role}/{name}")
                readers.append(reader)
                indexes.append([header.index(field) for field in fields])
            for i, (row, *parts) in enumerate(zip_longest(source, *readers), 1):
                if row is None or any(part != [row[j] for j in indices]
                                      for part, indices in zip(parts, indexes)):
                    raise ValueError(f"Projection mismatch in {name}, source row {i}")


def quality(db):
    keys = {"orders":"order_id", "customers":"customer_id", "products":"product_id",
            "sellers":"seller_id", "order_items":"order_id,order_item_id",
            "order_payments":"order_id,payment_sequential", "order_reviews":"review_id",
            "geolocation":"geolocation_zip_code_prefix",
            "product_category_name_translation":"product_category_name"}
    def scalar(sql):
        return db.execute(sql).fetchone()[0]
    checks = {}
    for table, key in keys.items():
        total = scalar(f"SELECT COUNT(*) FROM {table}")
        unique = scalar(f"SELECT COUNT(*) FROM (SELECT DISTINCT {key} FROM {table})")
        checks[table + "_excess_rows_over_distinct_" + key] = total - unique
    for table in ("order_items", "order_payments", "order_reviews"):
        db.execute(f"CREATE INDEX {table}_order ON {table}(order_id)")
        checks["orders_without_" + table] = scalar(
            f"SELECT COUNT(*) FROM orders o WHERE NOT EXISTS "
            f"(SELECT 1 FROM {table} t WHERE t.order_id=o.order_id)")
        checks["orders_with_multiple_" + table] = scalar(
            f"SELECT COUNT(*) FROM (SELECT order_id FROM {table} GROUP BY order_id HAVING COUNT(*)>1)")
    relations = [
        ("orders","customer_id","customers","customer_id"),
        ("order_items","order_id","orders","order_id"),
        ("order_reviews","order_id","orders","order_id"),
        ("order_payments","order_id","orders","order_id"),
        ("order_items","seller_id","sellers","seller_id"),
        ("order_items","product_id","products","product_id"),
        ("products","product_category_name","product_category_name_translation","product_category_name"),
        ("customers","customer_zip_code_prefix","geolocation","geolocation_zip_code_prefix"),
        ("sellers","seller_zip_code_prefix","geolocation","geolocation_zip_code_prefix"),
    ]
    for child, field, parent, target in relations:
        checks[f"{child}.{field}_nonblank_rows_without_{parent}.{target}"] = scalar(
            f"SELECT COUNT(*) FROM {child} WHERE {field}!='' AND {field} NOT IN "
            f"(SELECT {target} FROM {parent})")
    checks["orders_delivered_before_carrier_handoff"] = scalar(
        "SELECT COUNT(*) FROM orders WHERE order_delivered_customer_date!='' AND "
        "order_delivered_carrier_date!='' AND order_delivered_customer_date<order_delivered_carrier_date")
    return checks


def prepare(root=ROOT):
    raw = root / "data/raw"
    policy_path = root / "config/olist-views.json"
    policy = json.loads(policy_path.read_text())
    hashes = validate_archive(raw, policy)
    archive_hash = digest(raw / "olist.zip")
    run = "prep-" + uuid.uuid4().hex
    report = root / "results/development" / run
    report.mkdir(parents=True, exist_ok=False)
    parent = root / "data/derived/restricted"
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        stage = Path(tmp)
        views = stage / "views"
        for role in (*ROLES, "full"):
            (views / role).mkdir(parents=True)
        with closing(sqlite3.connect(stage / "profile.sqlite")) as db:
            profiles = {t:project(t,s,raw,views,db) for t,s in policy.items()}
            diagnostics = quality(db)
        verify_views(policy, raw, views)
        if validate_archive(raw, policy) != hashes or digest(raw / "olist.zip") != archive_hash:
            raise ValueError("Raw inputs changed during preparation")
        manifest = {"kind":"development", "id":run, "utc":datetime.now(timezone.utc).isoformat(),
                    "publisher":"Olist", "source":SOURCE, "license":"CC BY-NC-SA 4.0",
                    "archive_sha256":archive_hash, "source_sha256":hashes,
                    "policy_sha256":digest(policy_path), "script_sha256":digest(Path(__file__)),
                    "tables":profiles, "diagnostics":diagnostics,
                    "view_sha256":{str(p.relative_to(views)):digest(p) for p in views.glob("*/*.csv")}}
        (report / "profile.json").write_text(json.dumps(manifest, indent=2) + "\n")
        (views / "profile.json").write_text(json.dumps(manifest, indent=2) + "\n")
        views.rename(parent / run)
    print("Verified raw bytes and every projected cell:", run)
    return run


if __name__ == "__main__":
    prepare()
