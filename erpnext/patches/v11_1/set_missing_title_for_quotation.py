import frappe


def execute():
	frappe.reload_doctype("Quotation")
	from frappe.query_builder.functions import Coalesce, NullIf

	quotation = frappe.qb.DocType("Quotation")
	customer = frappe.qb.DocType("Customer")
	lead = frappe.qb.DocType("Lead")
	for party_type, party, title in (
		("Customer", customer, customer.customer_name),
		("Lead", lead, Coalesce(NullIf(lead.company_name, ""), lead.lead_name)),
	):
		(
			frappe.qb.update(quotation)
			.join(party)
			.on(quotation.party_name == party.name)
			.set(quotation.customer_name, title)
			.where(quotation.customer_name.isnull() & (quotation.quotation_to == party_type))
		).run()
