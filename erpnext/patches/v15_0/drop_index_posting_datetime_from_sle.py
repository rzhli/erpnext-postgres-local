from frappe.database.utils import drop_index_if_exists


def execute():
	table = "tabStock Ledger Entry"
	index = "posting_datetime_creation_index"

	drop_index_if_exists(table, index)
