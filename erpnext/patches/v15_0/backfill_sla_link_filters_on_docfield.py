import frappe


def execute():
	for docfield in frappe.get_all(
		"DocField",
		filters={
			"parenttype": "DocType",
			"fieldname": "service_level_agreement",
			"fieldtype": "Link",
			"options": "Service Level Agreement",
		},
		fields=["name", "parent", "link_filters"],
	):
		# Checking an empty JSON field in a query compares it with an empty string,
		# which PostgreSQL does not support. Filter the small result set in Python.
		if docfield.link_filters:
			continue

		link_filters = frappe.as_json(
			[["Service Level Agreement", "document_type", "=", docfield.parent]], indent=None
		)
		frappe.db.set_value("DocField", docfield.name, "link_filters", link_filters, update_modified=False)
		frappe.clear_cache(doctype=docfield.parent)
