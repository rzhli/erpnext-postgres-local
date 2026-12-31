import frappe


def execute():
	frappe.reload_doc("stock", "doctype", "material_request_item")
	frappe.reload_doc("selling", "doctype", "sales_order_item")

	from frappe.query_builder.functions import Round

	item = frappe.qb.DocType("Item")
	for doctype in ["Sales Order", "Material Request"]:
		parent = frappe.qb.DocType(doctype)
		child = frappe.qb.DocType(f"{doctype} Item")
		if doctype == "Material Request":
			condition = (parent.per_ordered < 100) & (parent.material_request_type == "Manufacture")
		else:
			condition = (child.stock_qty > child.produced_qty) & (Round(parent.per_delivered, 2) < 100)

		(
			frappe.qb.update(child)
			.join(parent)
			.on(child.parent == parent.name)
			.join(item)
			.on(child.item_code == item.name)
			.set(child.bom_no, item.default_bom)
			.where((child.docstatus < 2) & (item.default_bom != "") & condition)
		).run()
