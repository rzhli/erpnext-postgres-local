import frappe
from frappe.database.utils import drop_index_if_exists

BATCH_SIZE = 10000


def execute():
	last_name = ""
	while names := get_bundle_names(last_name):
		set_posting_datetime(names)
		frappe.db.commit()
		last_name = names[-1]

	drop_indexes()


def get_bundle_names(last_name):
	sabb = frappe.qb.DocType("Serial and Batch Bundle")

	return (
		frappe.qb.from_(sabb)
		.select(sabb.name)
		.where(sabb.name > last_name)
		.orderby(sabb.name)
		.limit(BATCH_SIZE)
	).run(pluck=True)


def set_posting_datetime(names):
	sabb = frappe.qb.DocType("Serial and Batch Bundle").as_("sabb")
	sle = frappe.qb.DocType("Stock Ledger Entry")

	(
		frappe.qb.update(sabb)
		.join(sle)
		.on(sabb.name == sle.serial_and_batch_bundle)
		.set(sabb.posting_datetime, sle.posting_datetime)
		.where((sle.is_cancelled == 0) & sabb.name.isin(names))
	).run()


def drop_indexes():
	table = "tabSerial and Batch Bundle"
	index_list = ["voucher_no_index", "item_code_index", "warehouse_index", "company_index"]

	for index in index_list:
		drop_index_if_exists(table, index)
