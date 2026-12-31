from frappe.database.utils import drop_index_if_exists


def execute():
	table = "tabStock Ledger Entry"
	index_list = ["posting_datetime_creation_index", "item_warehouse", "batch_no_item_code_warehouse_index"]

	for index in index_list:
		drop_index_if_exists(table, index)
