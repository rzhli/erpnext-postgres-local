import frappe


def execute():
	if not frappe.db.exists("BOM", {"docstatus": 1}):
		return

	# Added is_stock_item to handle Read Only based on condition for the rate field
	component = frappe.qb.DocType("BOM Item")
	item = frappe.qb.DocType("Item")
	(
		frappe.qb.update(component)
		.join(item)
		.on(component.item_code == item.name)
		.set(component.is_stock_item, item.is_stock_item)
	).run()
