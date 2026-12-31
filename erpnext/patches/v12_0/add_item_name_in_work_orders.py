import frappe


def execute():
	frappe.reload_doc("manufacturing", "doctype", "work_order")

	work_order = frappe.qb.DocType("Work Order")
	item = frappe.qb.DocType("Item")
	(
		frappe.qb.update(work_order)
		.join(item)
		.on(work_order.production_item == item.item_code)
		.set(work_order.item_name, item.item_name)
	).run()
	frappe.db.commit()
