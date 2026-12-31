# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("stock", "doctype", "item_price")

	price = frappe.qb.DocType("Item Price")
	item = frappe.qb.DocType("Item")
	(
		frappe.qb.update(price)
		.join(item)
		.on(price.item_code == item.name)
		.set(price.brand, item.brand)
		.where(item.brand != "")
	).run()
