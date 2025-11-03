from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from .models import StudentAnswer, AnswerSeries
from .forms import StudentRegisterForm, StudentAnswerForm
import csv
from django.http import HttpResponse
from django.db.models import Count
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment
from django.contrib.auth import logout
from django.shortcuts import redirect


def is_teacher(user):
    return user.is_staff or user.groups.filter(name="Teachers").exists()


def user_logout(request):
    """
    学生・教員共通のログアウト処理
    """
    logout(request)
    return redirect('/')  # ログインページへ戻す

def is_teacher(user):
    return user.is_staff or user.groups.filter(name="Teachers").exists()

def login_or_register(request):
    """
    学籍番号と氏名を入力 → 自動ユーザー作成 or ログイン
    """
    if request.method == "POST":
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            student_code = form.cleaned_data["student_code"]
            name = form.cleaned_data["name"]

            user, created = User.objects.get_or_create(username=student_code)
            if created:
                user.set_password(student_code)
                user.first_name = name
                user.save()

            user = authenticate(username=student_code, password=student_code)
            if user:
                login(request, user)
                return redirect("select_form")
    else:
        form = StudentRegisterForm()
    return render(request, "examapp/login_or_register.html", {"form": form})

@login_required
def select_form(request):
    return render(request, "examapp/select_form.html", {"series_list": AnswerSeries.choices})

@login_required
def answer_form(request, series):
    """
    各設問ごとに独立して提出できる回答フォーム
    """
    answer, created = StudentAnswer.objects.get_or_create(student=request.user, series=series)

    # すでに全設問提出済みなら編集不可
    if answer.submitted:
        return render(request, "examapp/answer_form.html", {"submitted": True, "series": series})

    if request.method == "POST":
        question = request.POST.get("question")  # 押されたボタンの番号
        if question:
            field_name = f"q{question}"
            value = request.POST.get(field_name, "")

            # ここで学籍番号・氏名は上書きしないようにする
            # ただし初回入力時に空なら保存しておく
            if not answer.student_code:
                answer.student_code = request.POST.get("student_code", "")
            if not answer.name:
                answer.name = request.POST.get("name", "")

            setattr(answer, field_name, value)
            answer.save()

    # 再表示時に現在の値をフォームに反映
    form = StudentAnswerForm(instance=answer)

    return render(request, "examapp/answer_form.html", {
        "form": form,
        "series": series
    })

@user_passes_test(is_teacher)
def export_answers_json(request):
    data = list(StudentAnswer.objects.all().values())
    return JsonResponse(data, safe=False)

@user_passes_test(is_teacher)
def export_answers_csv(request):
    """
    提出済みの回答をCSVでダウンロード
    """
    answers = StudentAnswer.objects.filter(submitted=True).order_by("series", "student_code")

    # CSV HTTPレスポンス設定
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="answers_export.csv"'

    writer = csv.writer(response)
    writer.writerow(["シリーズ", "学籍番号", "氏名", "Q3", "Q4", "Q5", "Q6", "Q7", "提出日"])

    for a in answers:
        writer.writerow([
            a.series,
            a.student_code,
            a.name,
            a.q3,
            a.q4,
            a.q5,
            a.q6,
            a.q7,
            a.created_at.strftime("%Y-%m-%d %H:%M"),
        ])

    return response

@user_passes_test(is_teacher)
def summary_by_series(request):
    """
    各シリーズごとの提出済み回答数と未提出数を集計
    """
    all_series = [code for code, _ in AnswerSeries.choices]
    summary = []

    total_students = User.objects.filter(is_staff=False).count()  # 登録学生数

    for s in all_series:
        submitted_count = StudentAnswer.objects.filter(series=s, submitted=True).count()
        pending_count = total_students - submitted_count
        summary.append({
            "series": s,
            "submitted": submitted_count,
            "pending": max(pending_count, 0),
        })

    return render(request, "examapp/summary_by_series.html", {"summary": summary})

@user_passes_test(is_teacher)
def summary_page(request):
    """
    シリーズごとの提出状況を表示（途中回答も含む）
    """
    summaries = []
    for series, label in AnswerSeries.choices:
        total = StudentAnswer.objects.filter(series=series).count()
        completed = StudentAnswer.objects.filter(series=series, submitted=True).count()
        in_progress = total - completed
        summaries.append({
            "series": series,
            "label": label,
            "total": total,
            "completed": completed,
            "in_progress": in_progress,
        })
    return render(request, "examapp/summary.html", {"summaries": summaries})


@user_passes_test(is_teacher)
def series_detail(request, series):
    """
    シリーズ別詳細ページ（途中回答も含む）
    """
    answers = StudentAnswer.objects.filter(series=series).order_by("student_code")
    return render(request, "examapp/series_detail.html", {"series": series, "answers": answers})


@user_passes_test(is_teacher)
def export_series_excel(request, series):
    """
    指定シリーズの全回答（途中も含む）をExcel出力
    """
    answers = StudentAnswer.objects.filter(series=series).order_by("student_code")

    wb = Workbook()
    ws = wb.active
    ws.title = f"シリーズ_{series}"

    headers = ["シリーズ", "学籍番号", "氏名", "Q1", "Q2", "Q3", "Q4", "Q5", "提出済み", "最終更新"]
    ws.append(headers)

    for a in answers:
        ws.append([
            a.series,
            a.student_code or "",
            a.name or "",
            a.q1 or "",
            a.q2 or "",
            a.q3 or "",
            a.q4 or "",
            a.q5 or "",
            "✅" if a.submitted else "途中",
            a.created_at.strftime("%Y-%m-%d %H:%M"),
        ])

    for i, header in enumerate(headers, 1):
        col = get_column_letter(i)
        ws.column_dimensions[col].width = 15
        for cell in ws[col]:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="series_{series}_answers.xlsx"'
    wb.save(response)
    return response

def export_all_excel(request):
    """
    全シリーズの学生回答（途中回答を含む）をExcelで一括エクスポート
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "全シリーズ回答"

    headers = ["シリーズ", "学籍番号", "氏名", "Q1", "Q2", "Q3", "Q4", "Q5", "提出状況", "最終更新"]
    ws.append(headers)

    answers = StudentAnswer.objects.all().order_by("series", "student_code")

    for a in answers:
        ws.append([
            a.series,
            a.student_code or "",
            a.name or "",
            a.q1 or "",
            a.q2 or "",
            a.q3 or "",
            a.q4 or "",
            a.q5 or "",
            "✅" if a.submitted else "途中",
            a.created_at.strftime("%Y-%m-%d %H:%M"),
        ])

    for i, header in enumerate(headers, 1):
        col = get_column_letter(i)
        ws.column_dimensions[col].width = 15
        for cell in ws[col]:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="all_series_answers.xlsx"'
    wb.save(response)
    return response