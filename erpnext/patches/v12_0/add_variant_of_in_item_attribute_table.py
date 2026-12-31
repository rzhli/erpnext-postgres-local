import frappe


def execute():
	frappe.reload_doc("stock", "doctype", "item_variant_attribute")
	attribute = frappe.qb.DocType("Item Variant Attribute")
	item = frappe.qb.DocType("Item")
	(
		frappe.qb.update(attribute)
		.join(item)
		.on(item.name == attribute.parent)
		.set(attribute.variant_of, item.variant_of)
	).run()
