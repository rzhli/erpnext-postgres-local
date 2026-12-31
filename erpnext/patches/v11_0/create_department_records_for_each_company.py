import frappe
from frappe import _
from frappe.utils.nestedset import rebuild_tree


def execute():
	frappe.local.lang = frappe.db.get_default("lang") or "en"

	for doctype in ["department", "leave_period", "staffing_plan", "job_opening"]:
		frappe.reload_doc("hr", "doctype", doctype)
	frappe.reload_doc("Payroll", "doctype", "payroll_entry")

	companies = frappe.db.get_all("Company", fields=["name", "abbr"])
	departments = frappe.db.get_all("Department")
	comp_dict = {}

	# create a blank list for each company
	for company in companies:
		comp_dict[company.name] = {}

	for department in departments:
		# skip root node
		if _(department.name) == _("All Departments"):
			continue

		# for each company, create a copy of the doc
		department_doc = frappe.get_doc("Department", department)
		for company in companies:
			copy_doc = frappe.copy_doc(department_doc)
			copy_doc.update({"company": company.name})
			try:
				copy_doc.insert()
			except frappe.DuplicateEntryError:
				pass
			# append list of new department for each company
			comp_dict[company.name][department.name] = copy_doc.name

	rebuild_tree("Department")
	doctypes = ["Asset", "Employee", "Payroll Entry", "Staffing Plan", "Job Opening"]

	for d in doctypes:
		update_records(d, comp_dict)

	update_instructors(comp_dict)

	frappe.local.lang = "en"


def update_records(doctype, comp_dict):
	_update_departments(doctype, "company", comp_dict)


def update_instructors(comp_dict):
	employees = frappe.get_all("Employee", fields=["name", "company"])
	_update_departments(
		"Instructor", "employee", {row.name: comp_dict.get(row.company, {}) for row in employees}
	)


def _update_departments(doctype, key, mappings):
	from frappe.query_builder import Case

	table = frappe.qb.DocType(doctype)
	department = Case()
	has_updates = False
	for owner, records in mappings.items():
		for old_name, new_name in records.items():
			department = department.when((table[key] == owner) & (table.department == old_name), new_name)
			has_updates = True

	if has_updates:
		frappe.qb.update(table).set(table.department, department.else_(table.department)).run()
