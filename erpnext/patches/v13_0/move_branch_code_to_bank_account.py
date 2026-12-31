# Copyright (c) 2019, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("accounts", "doctype", "bank_account")
	frappe.reload_doc("accounts", "doctype", "bank")

	if frappe.db.has_column("Bank", "branch_code") and frappe.db.has_column("Bank Account", "branch_code"):
		account = frappe.qb.DocType("Bank Account")
		bank = frappe.qb.DocType("Bank")
		(
			frappe.qb.update(account)
			.join(bank)
			.on(account.bank == bank.name)
			.set(account.branch_code, bank.branch_code)
			.where((bank.branch_code != "") & (account.branch_code.isnull() | (account.branch_code == "")))
		).run()
