from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import CustomUser, Article
from django.core.mail import send_mail
from .utils import generate_otp
from .content_filter import is_content_safe

# ---------------------- LOGIN/SIGNUP ----------------------
def login_page(request):
    return render(request, 'login.html')

def handle_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        try:
            user = CustomUser.objects.get(username=username, password=password)
            request.session['user_id'] = user.id
            request.session['user_type'] = user.user_type
            if user.user_type == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('user_dashboard')
        except CustomUser.DoesNotExist:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return redirect('login')

def handle_logout(request):
    request.session.flush()
    return redirect('login')

def signup_page(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user_type = request.POST['user_type']
        if CustomUser.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})
        CustomUser.objects.create(username=username, password=password, user_type=user_type)
        return redirect('login')
    return render(request, 'signup.html')

# ---------------------- DASHBOARDS ----------------------
def admin_dashboard(request):
    if request.session.get('user_type') != 'admin':
        return redirect('login')

    # Get logged-in admin
    user_id = request.session.get('user_id')
    admin_user = CustomUser.objects.get(id=user_id)

    # Show only articles by this admin
    articles = Article.objects.filter(author=admin_user).order_by('-created_at')
    return render(request, 'admin_dashboard.html', {'articles': articles})

def user_dashboard(request):
    if request.session.get('user_type') != 'user':
        return redirect('login')
    category = request.GET.get('category')
    if category:
        articles = Article.objects.filter(category=category).order_by('-created_at')
    else:
        articles = Article.objects.all().order_by('-created_at')
    return render(request, 'user_dashboard.html', {'articles': articles})
def article_detail(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    return render(request, 'article_detail.html', {'article': article})

# ---------------------- ADMIN CRUD ----------------------
def post_article(request):
    if request.method == "POST":
        user_id = request.session.get('user_id')
        author = CustomUser.objects.get(id=user_id)

        if author.user_type != 'admin':
            return HttpResponse("Unauthorized", status=403)

        description = request.POST['description']

        if not is_content_safe(description):
            articles = Article.objects.filter(author=author)
            return render(request, 'admin_dashboard.html', {
                'articles': articles,
                'error': 'Article contains inappropriate content'
            })

        Article.objects.create(
            title=request.POST['title'],
            description=description,
            category=request.POST['category'],
            reference_link=request.POST.get('reference_link', ''),
            author=author,
            image=request.FILES.get('image'),
            pdf=request.FILES.get('pdf')
        )
        return redirect('admin_dashboard')

    return redirect('login')


def update_article(request, article_id):
    if request.session.get('user_type') != 'admin':
        return redirect('login')
    article = get_object_or_404(Article, id=article_id)
    if request.method == 'POST':
        article.title = request.POST['title']
        article.description = request.POST['description']
        article.category = request.POST['category']
        article.reference_link = request.POST.get('reference_link', '')
        if request.FILES.get('image'):
            article.image = request.FILES['image']
        if request.FILES.get('pdf'):
            article.pdf = request.FILES['pdf']
        article.save()
        return redirect('admin_dashboard')
    return render(request, 'update_article.html', {'article': article})

def delete_article(request, article_id):
    if request.session.get('user_type') != 'admin':
        return redirect('login')
    article = get_object_or_404(Article, id=article_id)
    article.delete()
    return redirect('admin_dashboard')


def handle_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        try:
            user = CustomUser.objects.get(username=username, password=password)
            otp = generate_otp()

            request.session['otp'] = otp
            request.session['temp_user_id'] = user.id

            send_mail(
                'Your Login OTP',
                f'Your OTP is {otp}',
                'noreply@newsaggregator.com',
                [user.username],  # if username is email
                fail_silently=False,
            )

            return render(request, 'otp_verify.html')

        except CustomUser.DoesNotExist:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
def verify_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')

        if str(entered_otp) == str(request.session.get('otp')):
            user = CustomUser.objects.get(id=request.session.get('temp_user_id'))
            request.session['user_id'] = user.id
            request.session['user_type'] = user.user_type

            request.session.pop('otp', None)
            request.session.pop('temp_user_id', None)

            if user.user_type == 'admin':
                return redirect('admin_dashboard')
            return redirect('user_dashboard')

        return render(request, 'otp_verify.html', {'error': 'Invalid OTP'})

    return redirect('login')
