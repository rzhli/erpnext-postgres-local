from frappe.database.utils import drop_index_if_exists

from erpnext.stock.doctype.stock_ledger_entry.stock_ledger_entry import on_doctype_update


def execute():
	drop_index_if_exists("tabStock Ledger Entry", "posting_sort_index")

	on_doctype_update()
