# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import copy
from collections import OrderedDict

import frappe
from frappe import _
from frappe.utils import date_diff, flt

import erpnext


def execute(filters=None):
	if not filters:
		return [], [], None, []

	filters = frappe._dict(filters)
	filters.company = filters.get("company") or erpnext.get_default_company()

	validate_filters(filters)

	columns = get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)
	so_elapsed_time = {} if filters.get("group_by_item") else get_so_elapsed_time(data)

	if not data:
		return [], [], None, []

	data, chart_data = prepare_data(data, so_elapsed_time, filters)

	return columns, data, None, chart_data


def validate_filters(filters):
	if not filters.get("company"):
		frappe.throw(_("{0} is mandatory").format(_("Company")))

	from_date, to_date = filters.get("from_date"), filters.get("to_date")

	if not from_date and to_date:
		frappe.throw(_("From and To Dates are required."))
	elif date_diff(to_date, from_date) < 0:
		frappe.throw(_("To Date cannot be before From Date."))

	if filters.get("group_by_so") and filters.get("group_by_item"):
		frappe.throw(_("Group the report by Sales Order or by Item, not both."))


def get_conditions(filters):
	conditions = ""
	if filters.get("from_date") and filters.get("to_date"):
		conditions += " and so.transaction_date between %(from_date)s and %(to_date)s"

	conditions += " and so.company = %(company)s"

	if filters.get("sales_order"):
		conditions += " and so.name in %(sales_order)s"

	if filters.get("status"):
		conditions += " and so.status in %(status)s"

	if filters.get("warehouse"):
		conditions += " and soi.warehouse = %(warehouse)s"

	return conditions


def get_data(conditions, filters):
	data = frappe.db.sql(
		f"""
		SELECT
			so.transaction_date as date,
			soi.delivery_date as delivery_date,
			so.name as sales_order,
			so.status, so.customer, soi.item_code, soi.uom,
			(CURRENT_DATE - soi.delivery_date) as delay_days,
			CASE WHEN so.status in ('Completed','To Bill') THEN 0 ELSE (CURRENT_DATE - soi.delivery_date) END as delay,
			soi.qty, soi.delivered_qty,
			(soi.qty - soi.delivered_qty) AS pending_qty,
			COALESCE(SUM(sii.qty), 0) as billed_qty,
			soi.base_amount as amount,
			(soi.delivered_qty * soi.base_rate) as delivered_qty_amount,
			(soi.billed_amt * COALESCE(so.conversion_rate, 1)) as billed_amount,
			(soi.base_amount - (soi.billed_amt * COALESCE(so.conversion_rate, 1))) as pending_amount,
			soi.warehouse as warehouse,
			so.company, soi.name,
			soi.description as description
		FROM
			`tabSales Order` so,
			`tabSales Order Item` soi
		LEFT JOIN `tabSales Invoice Item` sii
			ON sii.so_detail = soi.name and sii.docstatus = 1
		WHERE
			soi.parent = so.name
			and so.status not in ('Stopped', 'On Hold')
			and so.docstatus = 1
			{conditions}
		GROUP BY
			so.transaction_date, soi.delivery_date, so.name, so.status, so.customer,
			soi.item_code, soi.uom, soi.qty, soi.delivered_qty, soi.base_amount, soi.base_rate,
			soi.billed_amt, so.conversion_rate, soi.warehouse, so.company, soi.name,
			soi.description
		ORDER BY so.transaction_date ASC, soi.item_code ASC
	""",
		filters,
		as_dict=1,
	)

	return data


def get_so_elapsed_time(data):
	"""
	query SO's elapsed time till latest delivery note
	"""
	so_elapsed_time = OrderedDict()
	if data:
		sales_orders = [x.sales_order for x in data]

		dn_elapsed_time = frappe.db.sql(
			"""
			SELECT
				so.name as sales_order,
				soi.item_code as so_item_code,
				so.transaction_date,
				MAX(dn.posting_date) as latest_delivery_date
			FROM
				`tabSales Order` so
			INNER JOIN `tabSales Order Item` soi
				ON soi.parent = so.name
			LEFT JOIN `tabDelivery Note Item` dni
				ON dni.so_detail = soi.name
			LEFT JOIN `tabDelivery Note` dn
				ON dni.parent = dn.name
			WHERE
				so.name in %(sales_orders)s
				AND dn.docstatus = 1
			GROUP BY so.name, soi.name, soi.item_code, so.transaction_date
			ORDER BY so.name, soi.name
			""",
			{"sales_orders": tuple(sales_orders)},
			as_dict=True,
		)

		for e in dn_elapsed_time:
			key = (e.sales_order, e.so_item_code)
			so_elapsed_time[key] = date_diff(e.latest_delivery_date, e.transaction_date) * 86400

	return so_elapsed_time


AGGREGATED_FIELDS = (
	"qty",
	"delivered_qty",
	"pending_qty",
	"billed_qty",
	"qty_to_bill",
	"amount",
	"delivered_qty_amount",
	"billed_amount",
	"pending_amount",
)


def prepare_data(data, so_elapsed_time, filters):
	completed, pending = 0, 0

	for row in data:
		completed += row["billed_amount"]
		pending += row["pending_amount"]

		row["qty_to_bill"] = flt(row["qty"]) - flt(row["billed_qty"])
		row["delay"] = 0 if row["delay"] and row["delay"] < 0 else row["delay"]
		row["time_taken_to_deliver"] = (
			so_elapsed_time.get((row.sales_order, row.item_code))
			if row["status"] in ("To Bill", "Completed")
			else 0
		)

	chart_data = prepare_chart_data(pending, completed)

	if filters.get("group_by_so"):
		data = group_by_sales_order(data)
	elif filters.get("group_by_item"):
		data = group_by_item(data)

	return data, chart_data


def group_by_sales_order(data):
	sales_order_map = {}

	for row in data:
		group = sales_order_map.get(row["sales_order"])
		if not group:
			sales_order_map[row["sales_order"]] = copy.deepcopy(row)
			continue

		group["delay"] = (
			min(group["delay"], row["delay"]) if row["delay"] and group["delay"] else group["delay"]
		)
		add_aggregated_fields(group, row)

	return list(sales_order_map.values())


def group_by_item(data):
	"""Group on company and UOM as well as the item.

	Quantities are in the line UOM and amounts are in the company currency, so neither sums
	across a second UOM of the same item or a second company.
	"""
	item_map = {}

	for row in data:
		key = (row["company"], row["item_code"], row["uom"])
		group = item_map.get(key)
		if not group:
			item_map[key] = copy.deepcopy(row)
			continue

		add_aggregated_fields(group, row)

	return sorted(item_map.values(), key=lambda row: (row["company"], row["item_code"], row["uom"]))


def add_aggregated_fields(group, row):
	for field in AGGREGATED_FIELDS:
		group[field] = flt(group[field]) + flt(row[field])


def prepare_chart_data(pending, completed):
	labels = [_("Amount to Bill"), _("Billed Amount")]

	return {
		"data": {"labels": labels, "datasets": [{"values": [pending, completed]}]},
		"type": "donut",
		"height": 300,
	}


def get_columns(filters):
	if filters.get("group_by_item"):
		return get_grouped_by_item_columns()

	columns = get_sales_order_columns()

	if not filters.get("group_by_so"):
		columns += get_item_columns()

	columns += get_quantity_columns() + get_amount_columns() + get_delivery_columns()

	if not filters.get("group_by_so"):
		columns.append(get_warehouse_column())

	columns.append(get_company_column())

	return columns


def get_grouped_by_item_columns():
	columns = [get_item_code_column(), get_uom_column()]
	columns += get_quantity_columns() + get_amount_columns()
	columns.append(get_company_column())

	return columns


def get_sales_order_columns():
	return [
		{"label": _("Date"), "fieldname": "date", "fieldtype": "Date", "width": 90},
		{
			"label": _("Sales Order"),
			"fieldname": "sales_order",
			"fieldtype": "Link",
			"options": "Sales Order",
			"width": 160,
		},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 130},
		{
			"label": _("Customer"),
			"fieldname": "customer",
			"fieldtype": "Link",
			"options": "Customer",
			"width": 130,
		},
	]


def get_item_columns():
	return [
		get_item_code_column(),
		{"label": _("Description"), "fieldname": "description", "fieldtype": "Small Text", "width": 100},
	]


def get_item_code_column():
	return {
		"label": _("Item Code"),
		"fieldname": "item_code",
		"fieldtype": "Link",
		"options": "Item",
		"width": 100,
	}


def get_uom_column():
	return {
		"label": _("UOM"),
		"fieldname": "uom",
		"fieldtype": "Link",
		"options": "UOM",
		"width": 100,
	}


def get_quantity_columns():
	return [
		{
			"label": _("Qty"),
			"fieldname": "qty",
			"fieldtype": "Float",
			"width": 120,
			"convertible": "qty",
		},
		{
			"label": _("Delivered Qty"),
			"fieldname": "delivered_qty",
			"fieldtype": "Float",
			"width": 120,
			"convertible": "qty",
		},
		{
			"label": _("Qty to Deliver"),
			"fieldname": "pending_qty",
			"fieldtype": "Float",
			"width": 120,
			"convertible": "qty",
		},
		{
			"label": _("Billed Qty"),
			"fieldname": "billed_qty",
			"fieldtype": "Float",
			"width": 80,
			"convertible": "qty",
		},
		{
			"label": _("Qty to Bill"),
			"fieldname": "qty_to_bill",
			"fieldtype": "Float",
			"width": 80,
			"convertible": "qty",
		},
	]


def get_amount_columns():
	return [
		{
			"label": _("Amount"),
			"fieldname": "amount",
			"fieldtype": "Currency",
			"width": 110,
			"options": "Company:company:default_currency",
			"convertible": "rate",
		},
		{
			"label": _("Billed Amount"),
			"fieldname": "billed_amount",
			"fieldtype": "Currency",
			"width": 110,
			"options": "Company:company:default_currency",
			"convertible": "rate",
		},
		{
			"label": _("Pending Amount"),
			"fieldname": "pending_amount",
			"fieldtype": "Currency",
			"width": 130,
			"options": "Company:company:default_currency",
			"convertible": "rate",
		},
		{
			"label": _("Amount Delivered"),
			"fieldname": "delivered_qty_amount",
			"fieldtype": "Currency",
			"width": 100,
			"options": "Company:company:default_currency",
			"convertible": "rate",
		},
	]


def get_delivery_columns():
	return [
		{"label": _("Delivery Date"), "fieldname": "delivery_date", "fieldtype": "Date", "width": 120},
		{"label": _("Delay (in Days)"), "fieldname": "delay", "fieldtype": "Data", "width": 100},
		{
			"label": _("Time Taken to Deliver"),
			"fieldname": "time_taken_to_deliver",
			"fieldtype": "Duration",
			"width": 100,
		},
	]


def get_warehouse_column():
	return {
		"label": _("Warehouse"),
		"fieldname": "warehouse",
		"fieldtype": "Link",
		"options": "Warehouse",
		"width": 100,
	}


def get_company_column():
	return {
		"label": _("Company"),
		"fieldname": "company",
		"fieldtype": "Link",
		"options": "Company",
		"width": 100,
	}
