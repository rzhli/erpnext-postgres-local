import frappe
from frappe.utils import getdate

from erpnext.setup.utils import get_exchange_rate


def execute():
	frappe.reload_doc("manufacturing", "doctype", "bom")
	frappe.reload_doc("manufacturing", "doctype", "bom_item")

	bom_table = frappe.qb.DocType("BOM")
	price_list = frappe.qb.DocType("Price List")
	(
		frappe.qb.update(bom_table)
		.join(price_list)
		.on(bom_table.buying_price_list == price_list.name)
		.set(bom_table.price_list_currency, price_list.currency)
		.set(bom_table.plc_conversion_rate, 1.0)
		.where((bom_table.docstatus < 2) & (bom_table.rm_cost_as_per == "Price List"))
	).run()

	for d in frappe.db.sql(
		"""
		SELECT
			bom.creation, bom.name, bom.price_list_currency as currency,
			company.default_currency as company_currency
		FROM
			`tabBOM` as bom, `tabCompany` as company
		WHERE
			bom.company = company.name AND bom.rm_cost_as_per = 'Price List' AND
			bom.price_list_currency != company.default_currency AND bom.docstatus < 2""",
		as_dict=1,
	):
		plc_conversion_rate = get_exchange_rate(
			d.currency, d.company_currency, getdate(d.creation), "for_buying"
		)

		frappe.db.set_value("BOM", d.name, "plc_conversion_rate", plc_conversion_rate)
