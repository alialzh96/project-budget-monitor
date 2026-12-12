import arabic_reshaper
from bidi.algorithm import get_display

# النص العربي الذي تريد طباعته
original_text = "أهلاً بك يا علي، لقد بدأ التطبيق العملي بنجاح!"

# معالجة الحروف والاتجاه
reshaped_text = arabic_reshaper.reshape(original_text)
bidi_text = get_display(reshaped_text)

# طباعة النص بشكل صحيح
print(bidi_text)

# باقي المتغيرات الحسابية
project_name = "نظام الاعتمادات الذكي"
initial_budget = 10000
spent_amount = 2500
remaining_budget = initial_budget - spent_amount

print("Initial Budget:", initial_budget)
print("Remaining Budget:", remaining_budget)

#فحص الميزانية واتخاذ القرار 
if remaining_budget > 5000:
    print("status: project budget is healthy and stable.")
else:
    print("status: warning! budget is getting low, check expenses.")
    
#قائمة بالمواقع الميدانية (لاحظ الاقواس المربعة والفواصل)
sites = ["Makkah", "Jeddah", "Taif", "al-Baha"]
#حلقة تكرارية تمر على كل موقع في القائمة (لاحظ النقطتين في النهاية)
for site in sites:
    # لاحظ المسافة البادئة قبل امر الطباعة
    print("checking operations in:", site)
print("All sites checked successfully!")

# تعريف الدالة (الالة)
def calculate_remaining(initial, spent):
    remaining = initial - spent
    return remaining

#استخدام الدالة واستدعاؤها 
project1_remaining = calculate_remaining(20000, 5000)
print("project 1 remaining:", project1_remaining)

project2_remaining = calculate_remaining(50000, 12000)
print("project 2 remaining:", project2_remaining)