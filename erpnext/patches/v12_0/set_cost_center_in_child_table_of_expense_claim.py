import frappe


def execute():
	frappe.reload_doc("hr", "doctype", "expense_claim_detail")
	detail = frappe.qb.DocType("Expense Claim Detail")
	claim = frappe.qb.DocType("Expense Claim")
	(
		frappe.qb.update(detail)
		.join(claim)
		.on(detail.parent == claim.name)
		.set(detail.cost_center, claim.cost_center)
	).run()
