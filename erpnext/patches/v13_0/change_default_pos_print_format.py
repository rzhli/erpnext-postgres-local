import frappe


def execute():
	frappe.db.sql(
		"""UPDATE `tabPOS Profile` profile
		SET `print_format` = 'POS Invoice'
		WHERE profile.`print_format` = 'Point of Sale'"""
	)
