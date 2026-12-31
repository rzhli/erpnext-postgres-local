# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("buying", "doctype", "buying_settings")
	frappe.db.set_single_value("Buying Settings", "backflush_raw_materials_of_subcontract_based_on", "BOM")

	frappe.reload_doc("stock", "doctype", "stock_entry_detail")
	detail = frappe.qb.DocType("Stock Entry Detail")
	entry = frappe.qb.DocType("Stock Entry")
	supplied = frappe.qb.DocType("Purchase Order Item Supplied")
	(
		frappe.qb.update(detail)
		.join(entry)
		.on(detail.parent == entry.name)
		.join(supplied)
		.on(supplied.rm_item_code == detail.item_code)
		.set(detail.subcontracted_item, supplied.main_item_code)
		.where((entry.purpose == "Send to Subcontractor") & (entry.docstatus == 1))
		.where(supplied.parenttype == "Purchase Order")
	).run()
