"""Create this release's stock indexes with schema-wide unique PostgreSQL names."""

import frappe


INDEXES = (
	("Serial and Batch Bundle", ("voucher_no", "voucher_type"), "erpnext_sabb_voucher_lookup"),
	("Sales Invoice Item", ("against_pick_list",), "erpnext_sii_against_pick_list"),
	("Sales Invoice Item", ("pick_list_item",), "erpnext_sii_pick_list_item"),
	("Delivery Note Item", ("pick_list_item",), "erpnext_dni_pick_list_item"),
	("Stock Entry Detail", ("pick_list_item",), "erpnext_sed_pick_list_item"),
	("Stock Entry Detail", ("project",), "erpnext_sed_project"),
	("Stock Ledger Entry", ("project",), "erpnext_sle_project"),
)


def indexed_columns(doctype):
	"""Return usable non-partial indexes, excluding included columns and expressions."""
	return frappe.db.sql(
		"""
		SELECT idx.relname AS index_name,
		       array_agg(att.attname::text ORDER BY key.ordinality) AS columns
		FROM pg_index AS spec
		JOIN pg_class AS tbl ON tbl.oid = spec.indrelid
		JOIN pg_namespace AS ns ON ns.oid = tbl.relnamespace
		JOIN pg_class AS idx ON idx.oid = spec.indexrelid
		CROSS JOIN LATERAL unnest(spec.indkey) WITH ORDINALITY AS key(attnum, ordinality)
		JOIN pg_attribute AS att ON att.attrelid = tbl.oid AND att.attnum = key.attnum
		WHERE ns.nspname = %s AND tbl.relname = %s
		  AND spec.indisvalid AND spec.indpred IS NULL AND spec.indexprs IS NULL
		  AND key.ordinality <= spec.indnkeyatts
		GROUP BY idx.relname
		""",
		(frappe.db.db_schema, "tab" + doctype),
		as_dict=True,
	)


def execute():
	if frappe.db.db_type != "postgres":
		return

	for doctype, fields, index_name in INDEXES:
		# PostgreSQL index names belong to the schema, not the table. A generic field
		# name can already exist on another table and silently defeat IF NOT EXISTS.
		if any(tuple(row.columns[: len(fields)]) == fields for row in indexed_columns(doctype)):
			continue
		frappe.db.add_index(doctype, list(fields), index_name=index_name)
