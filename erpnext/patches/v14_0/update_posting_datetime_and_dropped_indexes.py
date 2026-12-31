import frappe
from frappe.database.utils import drop_index_if_exists
from frappe.query_builder.functions import CombineDatetime

from erpnext.patches.v14_0.update_posting_datetime import set_posting_datetime


def execute():
	sle = frappe.qb.DocType("Stock Ledger Entry")
	set_posting_datetime(CombineDatetime(sle.posting_date, sle.posting_time))

	drop_indexes()


def drop_indexes():
	drop_index_if_exists("tabStock Ledger Entry", "posting_sort_index")
