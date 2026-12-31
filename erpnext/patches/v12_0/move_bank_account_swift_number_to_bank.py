import frappe


def execute():
	frappe.reload_doc("accounts", "doctype", "bank", force=1)

	if (
		frappe.db.table_exists("Bank")
		and frappe.db.table_exists("Bank Account")
		and frappe.db.has_column("Bank Account", "swift_number")
	):
		try:
			bank = frappe.qb.DocType("Bank")
			account = frappe.qb.DocType("Bank Account")
			(
				frappe.qb.update(bank)
				.join(account)
				.on(bank.name == account.bank)
				.set(bank.swift_number, account.swift_number)
			).run()
		except Exception:
			frappe.log_error("Bank to Bank Account patch migration failed")

	frappe.reload_doc("accounts", "doctype", "bank_account")
	frappe.reload_doc("accounts", "doctype", "payment_request")
