# Copyright (c) 2018, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("stock", "doctype", "item")
	frappe.db.sql(
		""" update `tabItem` set include_item_in_manufacturing = 1
		where coalesce(is_stock_item, 0) = 1"""
	)

	for doctype in ["BOM Item", "Work Order Item", "BOM Explosion Item"]:
		frappe.reload_doc("manufacturing", "doctype", frappe.scrub(doctype))

		component = frappe.qb.DocType(doctype)
		item = frappe.qb.DocType("Item")
		(
			frappe.qb.update(component)
			.join(item)
			.on(component.item_code == item.name)
			.set(component.include_item_in_manufacturing, 1)
			.where(item.is_stock_item == 1)
		).run()
