# 1. تعريف دالة حساب الميزانية وفحص حالتها وحفظ التقرير في ملف
def check_project_status(project_name, initial_budget, spent_amount):
    remaining = initial_budget - spent_amount
    
    # تحديد الحالة وتخزينها في متغير نصي
    if remaining >= 5000:
        status = "Healthy and stable."
    elif remaining > 0:
        status = "Warning! Budget is getting low."
    else:
        status = "Critical! Budget exceeded."

    # تجهيز نص التقرير كاملاً
    report = (
        f"\n----------------------------------------\n"
        f"--- Project Report ---\n"
        f"Project Name: {project_name}\n"
        f"Initial Budget: {initial_budget}\n"
        f"Spent Amount: {spent_amount}\n"
        f"Remaining Budget: {remaining}\n"
        f"Status: {status}\n"
        f"----------------------------------------\n"
    )

    # طباعة التقرير على الشاشة
    print(report)

    # حفظ التقرير تلقائياً في ملف خارجي اسمه reports.txt
    with open("reports.txt", "a") as file:
        file.write(report)
    print(">>> Report saved to reports.txt successfully!\n")

# 2. حلقة تكرارية مستمرة لإدخال عدة مشاريع
print("=== Digital Transformation Project Monitor Started ===")

def read_reports():
    try:
        with open("reports.txt", "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file if line.strip()]

        if not lines:
            print("لا توجد تقارير محفوظة حتى الآن.")
            return

        print("\n--- التقارير المحفوظة ---")
        for index, report in enumerate(lines, start=1):
            print(f"{index}. {report}")

    except FileNotFoundError:
        print("ملف التقارير غير موجود بعد.")
        
def search_reports(keyword):
    try:
        with open("reports.txt", "r", encoding="utf-8") as file:
            matches = [line.strip() for line in file if keyword.lower() in line.lower()]

        if not matches:
            print(f"لا توجد نتائج مطابقة لـ: {keyword}")
            return

        print(f"\n--- نتائج البحث عن ({keyword}) ---")
        for index, item in enumerate(matches, start=1):
            print(f"{index}. {item}")

    except FileNotFoundError:
        print("ملف التقارير غير موجود بعد.")
def summary_reports():
    try:
        with open("reports.txt", "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file if line.strip()]

        projects = [line for line in lines if line.startswith("Project Name:")]
        print(f"\nTotal matching project entries: {len(projects)}")
        print(f"Total non-empty lines in reports.txt: {len(lines)}")

    except FileNotFoundError:
        print("reports.txt not found yet.")

while True:
    # استقبال اسم المشروع
    name = input("Enter project name (or type 'exit' to quit): ").strip()
    if name.lower() == "reports":
        read_reports()
        continue
    if name.lower() == "search":
            term = input("Enter keyword to search: ").strip()
            search_reports(term)
            continue
    if name.lower() == "summary":
        summary_reports()
        continue
    # التحقق من خروج المستخدم
    if name.lower() == 'exit':
        print("System closed successfully. Good luck!")
        break
        
    # إذا ترك الحقل فارغاً، أعد السؤال بهدوء دون تكرار مزعج
    if not name:
        continue
    try:
        budget = float(input("enter initial budget: "))
        spent = float(input("enter spent amount: "))
    except ValueError:
        print("Invalid input! Please enter valid numbers for budget and spent amount.")
        continue

    check_project_status(name, budget, spent)

def save_report(report_text):
    with open("reports.txt", "a", encoding="utf-8") as file:
        file.write(report_text + "\n")
    print("تم حفظ التقرير بنجاح.")




    