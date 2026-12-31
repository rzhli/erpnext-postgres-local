import frappe


def execute():
	stock_item = frappe.qb.DocType("Asset Capitalization Stock Item")
	capitalization = frappe.qb.DocType("Asset Capitalization")
	receipt = frappe.qb.DocType("Purchase Receipt Item")
	(
		frappe.qb.update(stock_item)
		.join(capitalization)
		.on(stock_item.parent == capitalization.name)
		.join(receipt)
		.on(
			(receipt.item_code == stock_item.item_code)
			& (receipt.wip_composite_asset == capitalization.target_asset)
		)
		.set(stock_item.purchase_receipt_item, receipt.name)
		.where(stock_item.purchase_receipt_item.isnull() & (capitalization.docstatus == 1))
	).run()
