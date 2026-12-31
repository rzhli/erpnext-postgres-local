import frappe


def execute():
	"""
	set proper customer and supplier details for item price
	based on selling and buying values
	"""

	price = frappe.qb.DocType("Item Price")
	price_list = frappe.qb.DocType("Price List")
	for selling, reference, other in (
		(1, price.customer, price.supplier),
		(0, price.supplier, price.customer),
	):
		(
			frappe.qb.update(price)
			.join(price_list)
			.on(price.price_list == price_list.name)
			.set(price.reference, reference)
			.set(other, None)
			.where((price.selling == selling) & (price.buying == 1 - selling))
			.where(other.isnotnull() & (price_list.enabled == 1))
		).run()
