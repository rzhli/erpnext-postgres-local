import frappe


def execute():
	schedule = frappe.qb.DocType("Asset Depreciation Schedule")
	asset = frappe.qb.DocType("Asset")
	(
		frappe.qb.update(schedule)
		.join(asset)
		.on(schedule.asset == asset.name)
		.set(schedule.net_purchase_amount, asset.net_purchase_amount)
		.set(schedule.opening_number_of_booked_depreciations, asset.opening_number_of_booked_depreciations)
		.where(schedule.docstatus < 2)
		.where(
			(schedule.net_purchase_amount != asset.net_purchase_amount)
			| (
				schedule.opening_number_of_booked_depreciations
				!= asset.opening_number_of_booked_depreciations
			)
		)
	).run()
