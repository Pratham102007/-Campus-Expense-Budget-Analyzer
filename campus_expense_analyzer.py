# Campus Expense & Budget Analyzer - CTP Project
import csv, os
from datetime import datetime

EXPENSE_FILE, BUDGET_FILE = "expenses.csv", "budgets.csv"

def read_data(filename):
    if not os.path.exists(filename):
        with open(filename, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "category", "description", "amount"] if filename == EXPENSE_FILE else ["month", "budget"])
    with open(filename, newline="") as f:
        return list(csv.DictReader(f))

def save_data(filename, rows, fields):
    with open(filename, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

def month_input():
    month = input("Month (YYYY-MM): ").strip()
    try: datetime.strptime(month, "%Y-%m"); return month
    except ValueError: print("Invalid month format."); return None

def total(rows):
    return sum(float(x["amount"]) for x in rows)

def main():
    expenses, budgets = read_data(EXPENSE_FILE), read_data(BUDGET_FILE)
    expenses = [x for x in expenses if x.get("date") and x.get("category") and float(x.get("amount", 0) or 0) > 0]
    budgets = {x["month"]: float(x["budget"]) for x in budgets if x.get("month") and float(x.get("budget", 0) or 0) > 0}
    while True:
        print("\n--- CAMPUS EXPENSE & BUDGET ANALYZER ---")
        print("1 Dashboard  2 Add Expense  3 View Expenses  4 Set Budget")
        print("5 Budget Status  6 Category Analysis  7 Month Comparison  8 Export Report  9 Exit")
        choice = input("Choose (1-9): ").strip()
        if choice == "1":
            m = datetime.now().strftime("%Y-%m"); r = [x for x in expenses if x["date"].startswith(m)]
            print("Month:", m, "Transactions:", len(r), "Spent: Rs.", round(total(r), 2))
            print("Budget: Rs.", budgets.get(m, "Not set"))
        elif choice == "2":
            date = input("Date (YYYY-MM-DD): ").strip()
            try: datetime.strptime(date, "%Y-%m-%d"); amount = float(input("Amount: "))
            except ValueError: print("Invalid date or amount."); continue
            category, desc = input("Category: ").strip(), input("Description: ").strip()
            if amount <= 0 or not category: print("Enter a positive amount and category."); continue
            expenses.append(dict(date=date, category=category, description=desc, amount=amount))
            save_data(EXPENSE_FILE, expenses, ["date", "category", "description", "amount"]); print("Expense added.")
        elif choice == "3":
            m = input("Month (YYYY-MM) or press Enter for all: ").strip()
            rows = [x for x in expenses if not m or x["date"].startswith(m)]
            for x in rows: print(x["date"], x["category"], x["description"], "Rs.", x["amount"])
            if not rows: print("No expenses found.")
        elif choice == "4":
            m = month_input()
            if m:
                try: b = float(input("Monthly budget: "))
                except ValueError: print("Invalid amount."); continue
                if b <= 0: print("Budget must be positive."); continue
                budgets[m] = b; save_data(BUDGET_FILE, [dict(month=k, budget=v) for k, v in budgets.items()], ["month", "budget"]); print("Budget saved.")
        elif choice == "5":
            m = month_input()
            if m:
                spent, b = total([x for x in expenses if x["date"].startswith(m)]), budgets.get(m)
                if b is None: print("No budget set.")
                else:
                    print("Spent:", spent, "Budget:", b, "Remaining:", b-spent)
                    if spent > b: print("ALERT: Over budget!")
                    elif spent >= .9*b: print("WARNING: 90% budget reached!")
        elif choice == "6":
            m = month_input()
            if m:
                rows = [x for x in expenses if x["date"].startswith(m)]; sums = {}
                for x in rows: sums[x["category"]] = sums.get(x["category"], 0) + float(x["amount"])
                for k, v in sorted(sums.items(), key=lambda item: item[1], reverse=True): print(k, v, "({:.1f}%)".format(v/total(rows)*100))
                if not rows: print("No expenses found.")
        elif choice == "7":
            a, b = month_input(), month_input()
            if a and b:
                for m in (a, b): print(m, "spent: Rs.", total([x for x in expenses if x["date"].startswith(m)]))
        elif choice == "8":
            m = month_input()
            if m:
                rows = [x for x in expenses if x["date"].startswith(m)]; name = "report_" + m + ".txt"
                with open(name, "w") as f: f.write("Expense report: " + m + "\nTotal spent: Rs. " + str(total(rows)) + "\n" + "\n".join(str(x) for x in rows))
                print("Report saved as", name)
        elif choice == "9": print("Goodbye!"); break
        else: print("Invalid choice.")

if __name__ == "__main__": main()
