import frappe


def execute():
	component = frappe.qb.DocType("Work Order Item")
	item = frappe.qb.DocType("Item")
	(
		frappe.qb.update(component)
		.join(item)
		.on(component.item_code == item.name)
		.set(component.stock_uom, item.stock_uom)
		.where(component.docstatus == 1)
	).run()
