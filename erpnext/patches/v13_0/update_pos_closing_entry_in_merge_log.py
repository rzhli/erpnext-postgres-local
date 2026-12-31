# Copyright (c) 2020, Frappe Technologies Pvt. Ltd. and Contributors
# MIT License. See license.txt


import frappe
from pypika.terms import Bracket


def execute():
	frappe.reload_doc("accounts", "doctype", "POS Invoice Merge Log")
	frappe.reload_doc("accounts", "doctype", "POS Closing Entry")
	if frappe.db.count("POS Invoice Merge Log"):
		merge_log = frappe.qb.DocType("POS Invoice Merge Log")
		invoice = frappe.qb.DocType("POS Invoice Reference")
		closing = invoice.as_("closing")
		closing_entry = (
			frappe.qb.from_(closing)
			.select(closing.parent)
			.where((closing.pos_invoice == invoice.pos_invoice) & (closing.parenttype == "POS Closing Entry"))
			.limit(1)
		)
		(
			frappe.qb.update(merge_log)
			.join(invoice)
			.on(invoice.parent == merge_log.name)
			.set(merge_log.pos_closing_entry, Bracket(closing_entry))
		).run()

		frappe.db.sql("""UPDATE `tabPOS Closing Entry` SET status = 'Submitted' where docstatus = 1""")
		frappe.db.sql("""UPDATE `tabPOS Closing Entry` SET status = 'Cancelled' where docstatus = 2""")
