# Project Budget & Status Monitor

نظام متكامل لمتابعة ميزانيات المشاريع ومصروفاتها وحالتها المالية، مبني بهندسة طبقات واضحة باستخدام **Python** و**SQL Server** و**Power BI**.

## الفكرة الرئيسية
يساعد النظام على متابعة المشاريع، وتسجيل المصروفات التفصيلية لكل مشروع، وحساب المبلغ المتبقي وتحديث حالة المشروع تلقائياً (`Healthy and stable.`، `Warning! Budget is getting low.`، `Over budget!`)، مع عرض مؤشرات تحليلية تفاعلية في Power BI.

## هيكلة المشروع (Architecture)
* **`config.py`**: إعدادات الاتصال بقاعدة البيانات (`Server`، `Database`، `ODBC Driver`).
* **`database.py`**: طبقة البيانات ومنطق الأعمال الموحد (`DRY`) للتعامل مع الجداول والاستعلامات العلائقية.
* **`gui_app.py`**: واجهة سطح المكتب (`tkinter`) لإدارة المشاريع، إضافة المصروفات، استعراض سجل مصروفات كل مشروع، وتصدير التقارير بصيغة CSV.
* **`ProjectMonitorDashboard.pbix`**: لوحة تحكم تفاعلية في Power BI تعرض البطاقات، مخطط الحالات، المقارنات بين الميزانية والمصروف، وأدوات الفلترة (`Slicers`).

## قاعدة البيانات (`ProjectMonitorDB`)
* **`Projects`**: جدول المشاريع الأساسي (`Id`، `ProjectName`، `InitialBudget`، `SpentAmount`، `Status`).
* **`Expenses`**: جدول المصروفات التفصيلية (`ExpenseId`، `ProjectId`، `Description`، `Amount`، `ExpenseDate`) المرتبط بـ `Projects(Id)` عبر `FOREIGN KEY` مع `ON DELETE CASCADE`.

## طريقة التشغيل
1. تأكد من تشغيل خدمة SQL Server ووجود قاعدة البيانات `ProjectMonitorDB` وجدولي `Projects` و`Expenses`.
2. راجع بيانات الاتصال في `config.py`.
3. شغّل الواجهة من التيرمينال:
   ```bash
   python gui_app.py