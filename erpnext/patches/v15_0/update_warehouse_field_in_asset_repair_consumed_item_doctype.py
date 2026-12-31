import frappe


def execute():
	if frappe.db.has_column("Asset Repair", "warehouse"):
		consumed = frappe.qb.DocType("Asset Repair Consumed Item")
		repair = frappe.qb.DocType("Asset Repair")
		(
			frappe.qb.update(consumed)
			.join(repair)
			.on(repair.name == consumed.parent)
			.set(consumed.warehouse, repair.warehouse)
			.where(repair.warehouse != "")
		).run()
