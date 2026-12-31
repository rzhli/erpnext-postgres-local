import frappe
from frappe.query_builder.functions import Concat


def execute():
	update_sales_invoice_remarks()
	update_purchase_invoice_remarks()


def update_sales_invoice_remarks():
	_update_remarks("Sales Invoice", "po_no", "Against Customer Order ")


def update_purchase_invoice_remarks():
	_update_remarks("Purchase Invoice", "bill_no", "Against Supplier Invoice ")


def _update_remarks(doctype, reference_field, prefix):
	invoice = frappe.qb.DocType(doctype)
	remarks = Concat(prefix, invoice[reference_field])
	eligible = (invoice[reference_field] != "") & (invoice.docstatus == 1) & (invoice.remarks == "No Remarks")
	for ledger_type in ("GL Entry", "Payment Ledger Entry"):
		ledger = frappe.qb.DocType(ledger_type)
		(
			frappe.qb.update(ledger)
			.join(invoice)
			.on((ledger.voucher_type == doctype) & (ledger.voucher_no == invoice.name))
			.set(ledger.remarks, remarks)
			.where(eligible & (ledger.remarks == "No Remarks"))
		).run()

	frappe.qb.update(invoice).set(invoice.remarks, remarks).where(eligible).run()
