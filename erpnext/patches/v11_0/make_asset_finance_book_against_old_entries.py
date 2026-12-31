# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	frappe.reload_doc("assets", "doctype", "asset_finance_book")
	frappe.reload_doc("assets", "doctype", "depreciation_schedule")
	frappe.reload_doc("assets", "doctype", "asset_category")
	frappe.reload_doc("assets", "doctype", "asset")
	frappe.reload_doc("assets", "doctype", "asset_movement")
	frappe.reload_doc("assets", "doctype", "asset_category_account")

	if frappe.db.has_column("Asset", "warehouse"):
		asset = frappe.qb.DocType("Asset")
		warehouse = frappe.qb.DocType("Warehouse")
		(
			frappe.qb.update(asset)
			.join(warehouse)
			.on(asset.warehouse == warehouse.name)
			.set(asset.location, warehouse.warehouse_name)
		).run()

		for d in frappe.get_all("Asset"):
			doc = frappe.get_doc("Asset", d.name)
			if doc.calculate_depreciation:
				fb = doc.append(
					"finance_books",
					{
						"depreciation_method": doc.depreciation_method,
						"total_number_of_depreciations": doc.total_number_of_depreciations,
						"frequency_of_depreciation": doc.frequency_of_depreciation,
						"depreciation_start_date": doc.next_depreciation_date,
						"expected_value_after_useful_life": doc.expected_value_after_useful_life,
						"value_after_depreciation": doc.value_after_depreciation,
					},
				)

				fb.db_update()

		schedule = frappe.qb.DocType("Depreciation Schedule")
		asset = frappe.qb.DocType("Asset")
		(
			frappe.qb.update(schedule)
			.join(asset)
			.on(schedule.parent == asset.name)
			.set(schedule.depreciation_method, asset.depreciation_method)
			.set(schedule.finance_book_id, 1)
		).run()

		for category in frappe.get_all("Asset Category"):
			asset_category_doc = frappe.get_doc("Asset Category", category)
			row = asset_category_doc.append(
				"finance_books",
				{
					"depreciation_method": asset_category_doc.depreciation_method,
					"total_number_of_depreciations": asset_category_doc.total_number_of_depreciations,
					"frequency_of_depreciation": asset_category_doc.frequency_of_depreciation,
				},
			)

			row.db_update()
