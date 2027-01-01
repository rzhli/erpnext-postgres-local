import frappe


def execute():
	frappe.reload_doc("buying", "doctype", "supplier_quotation")
	frappe.db.sql(
		"""UPDATE `tabSupplier Quotation`
				SET valid_till = transaction_date + INTERVAL '1 month' WHERE docstatus < 2"""
	)
