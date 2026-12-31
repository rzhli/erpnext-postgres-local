# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("setup", "doctype", "target_detail")
	frappe.reload_doc("core", "doctype", "prepared_report")

	for d in ["Sales Person", "Sales Partner", "Territory"]:
		detail = frappe.qb.DocType("Target Detail")
		parent = frappe.qb.DocType(d)
		(
			frappe.qb.update(detail)
			.join(parent)
			.on(detail.parent == parent.name)
			.set(detail.distribution_id, parent.distribution_id)
			.where(parent.distribution_id != "")
		).run()

	frappe.delete_doc("Report", "Sales Partner-wise Transaction Summary")
	frappe.delete_doc("Report", "Sales Person Target Variance Item Group-Wise")
	frappe.delete_doc("Report", "Territory Target Variance Item Group-Wise")
