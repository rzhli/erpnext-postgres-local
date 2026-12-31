# Copyright (c) 2018, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	"""
	default supplier was not set in the item defaults for multi company instance,
	        this patch will set the default supplier

	"""
	if not frappe.db.has_column("Item", "default_supplier"):
		return

	frappe.reload_doc("stock", "doctype", "item_default")
	frappe.reload_doc("stock", "doctype", "item")

	companies = frappe.get_all("Company")
	if len(companies) > 1:
		defaults = frappe.qb.DocType("Item Default")
		item = frappe.qb.DocType("Item")
		(
			frappe.qb.update(defaults)
			.join(item)
			.on(defaults.parent == item.name)
			.set(defaults.default_supplier, item.default_supplier)
			.where(defaults.default_supplier.isnull() & (item.default_supplier != ""))
		).run()
