import frappe


def execute():
	# Erase all default item manufacturers that dont exist.
	item = frappe.qb.DocType("Item")
	manufacturer = frappe.qb.DocType("Manufacturer")

	(
		frappe.qb.update(item)
		.set(item.default_item_manufacturer, None)
		.where(item.default_item_manufacturer.isnotnull())
		.where(item.default_item_manufacturer.notin(frappe.qb.from_(manufacturer).select(manufacturer.name)))
	).run()
