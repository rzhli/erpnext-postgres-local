# Copyright (c) 2019, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("manufacturing", "doctype", "job_card")
	frappe.reload_doc("manufacturing", "doctype", "job_card_item")
	frappe.reload_doc("manufacturing", "doctype", "work_order_operation")

	card = frappe.qb.DocType("Job Card")
	operation = frappe.qb.DocType("Work Order Operation")
	(
		frappe.qb.update(card)
		.join(operation)
		.on(card.operation_id == operation.name)
		.set(card.hour_rate, operation.hour_rate)
		.where((card.docstatus < 2) & (operation.hour_rate > 0))
	).run()
