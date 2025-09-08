
import os, csv
from django.shortcuts import render, redirect, get_object_or_404
from .models import Article, Subject, Volume, LoginLog, UserProfile
from .forms import ArticleForm
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponseForbidden, JsonResponse, HttpResponse
from django.conf import settings
from django.contrib import messages
from django.db.models import Count
from django.views.decorators.http import require_http_methods
from django.db import models

def is_admin(user):
    admin_email = os.getenv('ADMIN_EMAIL', 'gokulvijayakumar76@gmail.com')
    return user.is_superuser or (hasattr(user, 'email') and user.email == admin_email)

def home(request):
    latest = Article.objects.filter(status='approved').order_by('-submitted_at')[:8]
    top_downloaded = Article.objects.filter(status='approved').order_by('-downloads')[:5]
    return render(request, 'articles/home.html', {'latest': latest, 'top_downloaded': top_downloaded})

def article_list(request):
    q = request.GET.get('q','').strip()
    articles = Article.objects.filter(status='approved').order_by('-submitted_at')
    if q:
        articles = articles.filter(models.Q(title__icontains=q) | models.Q(authors__icontains=q) | models.Q(abstract__icontains=q) | models.Q(keywords__icontains=q))
    subjects = Subject.objects.all()
    volumes = Volume.objects.all()
    return render(request, 'articles/article_list.html', {'articles': articles, 'subjects': subjects, 'volumes': volumes, 'q': q})

def article_detail(request, pk):
    art = get_object_or_404(Article, pk=pk, status='approved')
    art.views += 1
    art.save(update_fields=['views'])
    saved = False
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        if profile and art in profile.saved.all():
            saved = True
    return render(request, 'articles/article_detail.html', {'article': art, 'saved': saved})

@login_required
def submit_article(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            art = form.save(commit=False)
            art.submitted_by = request.user
            art.status = 'pending'
            art.save()
            messages.success(request, 'Article submitted and pending admin approval.')
            return redirect('articles:article_list')
    else:
        form = ArticleForm()
    return render(request, 'articles/submit_article.html', {'form': form})

@login_required
def download_article(request, pk):
    art = get_object_or_404(Article, pk=pk, status='approved')
    art.downloads += 1
    art.save(update_fields=['downloads'])
    return FileResponse(art.pdf.open('rb'), as_attachment=True, filename=art.pdf.name.split('/')[-1])

@login_required
def toggle_bookmark(request, pk):
    art = get_object_or_404(Article, pk=pk, status='approved')
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if art in profile.saved.all():
        profile.saved.remove(art)
        return JsonResponse({'saved': False})
    else:
        profile.saved.add(art)
        return JsonResponse({'saved': True})

@login_required
def admin_dashboard(request):
    if not is_admin(request.user):
        return HttpResponseForbidden('Admins only')
    pending = Article.objects.filter(status='pending').order_by('submitted_at')
    approved = Article.objects.filter(status='approved').order_by('-submitted_at')[:10]
    # Login stats
    total_login_events = LoginLog.objects.count()
    unique_users_logged_in = LoginLog.objects.values('user').distinct().count()
    recent_logs = LoginLog.objects.select_related('user')[:50]
    top_users = (LoginLog.objects.values('user__email').annotate(count=Count('id')).order_by('-count')[:10])
    # Article stats
    top_downloaded = Article.objects.order_by('-downloads')[:10]
    top_viewed = Article.objects.order_by('-views')[:10]
    # Chart data (simple per-user login counts)
    login_by_user = list(LoginLog.objects.values('user__email').annotate(count=Count('id')).order_by('-count')[:10])
    return render(request, 'articles/admin_dashboard.html', {
        'pending': pending, 'approved': approved, 'total_login_events': total_login_events,
        'unique_users_logged_in': unique_users_logged_in, 'recent_logs': recent_logs, 'top_users': top_users,
        'top_downloaded': top_downloaded, 'top_viewed': top_viewed, 'login_by_user': login_by_user
    })

@login_required
@require_http_methods(['POST'])
def api_approve_article(request, pk):
    if not is_admin(request.user):
        return JsonResponse({'ok': False, 'error': 'Admins only'}, status=403)
    art = get_object_or_404(Article, pk=pk)
    action = request.POST.get('action','approve')
    if action == 'approve':
        art.status = 'approved'
    elif action == 'reject':
        art.status = 'rejected'
    art.save(update_fields=['status'])
    return JsonResponse({'ok': True, 'status': art.status})

@login_required
def export_users_csv(request):
    if not is_admin(request.user):
        return HttpResponseForbidden('Admins only')
    from django.contrib.auth.models import User
    users = User.objects.all()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users.csv"'
    writer = csv.writer(response)
    writer.writerow(['id','email','username','is_staff','is_superuser','date_joined'])
    for u in users:
        writer.writerow([u.id, u.email, u.username, u.is_staff, u.is_superuser, u.date_joined])
    return response
