# Copyright (c) 2020, Frappe and Contributors
# License: GNU General Public License v3. See license.txt


import frappe


def execute():
	if not frappe.db.exists("DocType", "Issue"):
		return

	issue_table = frappe.qb.DocType("Issue")
	for actual, deadline, variance in (
		("first_responded_on", "response_by", "response_by_variance"),
		("resolution_date", "resolution_by", "resolution_by_variance"),
	):
		if not frappe.db.has_column("Issue", variance):
			continue

		issues = (
			frappe.qb.from_(issue_table)
			.select(issue_table.name, issue_table[actual], issue_table[deadline])
			.where(issue_table[actual].isnotnull() & issue_table[deadline].isnotnull())
			.where(issue_table[variance] < 0)
		).run(as_dict=True)
		for issue in issues:
			seconds = int(frappe.utils.time_diff_in_seconds(issue[deadline], issue[actual]))
			if seconds > 0:
				frappe.db.set_value("Issue", issue.name, variance, seconds, update_modified=False)
