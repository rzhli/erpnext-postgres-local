# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe

from erpnext.regional.italy import state_codes
from erpnext.regional.italy.setup import make_custom_fields, setup_report


def execute():
	company = frappe.get_all("Company", filters={"country": "Italy"})
	if not company:
		return

	frappe.reload_doc("regional", "report", "electronic_invoice_register")
	make_custom_fields()
	setup_report()

	# Set state codes
	condition = ""
	for state, code in state_codes.items():
		condition += f" when {frappe.db.escape(state)} then {frappe.db.escape(code)}"

	if condition:
		condition = f"state_code = (case state {condition} end),"

	frappe.db.sql(
		f"""
		UPDATE `tabAddress` set {condition} country_code = UPPER(coalesce((select code
			from `tabCountry` where name = `tabAddress`.country), ''))
			where country_code is null and state_code is null
	"""
	)

	invoice_item = frappe.qb.DocType("Sales Invoice Item")
	order = frappe.qb.DocType("Sales Order")
	(
		frappe.qb.update(invoice_item)
		.join(order)
		.on(invoice_item.sales_order == order.name)
		.set(invoice_item.customer_po_no, order.po_no)
		.set(invoice_item.customer_po_date, order.po_date)
		.where(order.po_no.isnotnull())
	).run()
