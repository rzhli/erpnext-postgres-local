import frappe


def execute():
	frappe.reload_doc("stock", "doctype", "bin")

	stock_bin = frappe.qb.DocType("Bin")
	warehouse = frappe.qb.DocType("Warehouse")
	(
		frappe.qb.update(stock_bin)
		.join(warehouse)
		.on(stock_bin.warehouse == warehouse.name)
		.set(stock_bin.company, warehouse.company)
		.where(stock_bin.company.isnull() | (stock_bin.company == ""))
	).run()
