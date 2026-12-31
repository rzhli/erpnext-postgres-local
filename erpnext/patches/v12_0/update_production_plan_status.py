# Copyright (c) 2021, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

import frappe


def execute():
	frappe.reload_doc("manufacturing", "doctype", "production_plan")
	frappe.db.sql(
		"""UPDATE `tabProduction Plan`
		SET status = 'Completed'
		WHERE status != 'Completed' AND total_produced_qty >= total_planned_qty
		AND name IN (
			SELECT production_plan FROM `tabWork Order`
			GROUP BY production_plan
			HAVING COUNT(status) = COUNT(*)
		)"""
	)
