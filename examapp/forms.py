from django import forms
from .models import StudentAnswer

# ✅ 学籍番号と氏名入力フォーム（ログイン・登録用）
class StudentRegisterForm(forms.Form):
    student_code = forms.CharField(label="学籍番号", max_length=20)
    name = forms.CharField(label="氏名", max_length=50)

# ✅ 回答フォーム（Q1〜Q5）
class StudentAnswerForm(forms.ModelForm):
    class Meta:
        model = StudentAnswer
        fields = ['student_code', 'name', 'q1', 'q2', 'q3', 'q4', 'q5']
        labels = {
            "student_code": "学籍番号",
            "name": "氏名",
            "q1": "設問1",
            "q2": "設問2",
            "q3": "設問3",
            "q4": "設問4",
            "q5": "設問5",
        }
        widgets = {f"q{i}": forms.Textarea(attrs={"rows": 2}) for i in range(1, 6)}
