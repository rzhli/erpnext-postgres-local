import frappe


def execute():
	frappe.reload_doc("accounts", "doctype", "gl_entry")

	account = frappe.qb.DocType("Account")
	accounts = (
		frappe.qb.from_(account)
		.select(account.name)
		.where(account.account_type.isin(["Receivable", "Payable"]))
	)
	for doctype in ["Sales Invoice", "Purchase Invoice", "Journal Entry"]:
		frappe.reload_doc("accounts", "doctype", frappe.scrub(doctype))

		entry = frappe.qb.DocType("GL Entry")
		voucher = frappe.qb.DocType(doctype)
		(
			frappe.qb.update(entry)
			.join(voucher)
			.on(entry.voucher_no == voucher.name)
			.set(entry.due_date, voucher.due_date)
			.where((entry.voucher_type == doctype) & entry.party.isnotnull() & entry.account.isin(accounts))
		).run()
