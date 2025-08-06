from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import Profile, BlogPost, BlogCategory
from datetime import datetime

# Create your views here.
def homepage(request):
    return render(request, 'home/home.html')

def registration(request):
    if request.method == 'POST':
        # Get form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        date_of_birth = request.POST.get('date_of_birth')
        
        # Validation
        if not all([first_name, last_name, email, username, password, phone]):
            messages.error(request, 'All fields except date of birth are required.')
            return render(request, 'home/registration.html')
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'home/registration.html')
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'home/registration.html')
        
        try:
            # Create User
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            # Parse date of birth if provided
            dob = None
            if date_of_birth:
                try:
                    dob = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
                except ValueError:
                    user.delete()  # Clean up user if date parsing fails
                    messages.error(request, 'Invalid date format.')
                    return render(request, 'home/registration.html')
            
            # Create Profile
            Profile.objects.create(
                user=user,
                phone=phone,
                date_of_birth=dob
            )
            
            messages.success(request, 'Registration successful! You can now login.')
            return redirect('login')  # redirect to login page
            
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'home/registration.html')
    
    else:
        # Render the registration form
        return render(request, 'home/registration.html')

def login_view(request):
    if request.method == 'POST':
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        
        # Validation
        if not phone or not password:
            messages.error(request, 'Phone and password are required.')
            return render(request, 'home/login.html')
        
        try:
            # Find user by phone number through Profile model
            profile = Profile.objects.get(phone=phone)
            user = profile.user
            
            # Authenticate using username and password
            authenticated_user = authenticate(request, username=user.username, password=password)
            
            if authenticated_user is not None:
                login(request, authenticated_user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('homepage')
            else:
                messages.error(request, 'Invalid phone number or password.')
                return render(request, 'home/login.html')
                
        except Profile.DoesNotExist:
            messages.error(request, 'Invalid phone number or password.')
            return render(request, 'home/login.html')
        except Exception as e:
            messages.error(request, f'Login failed: {str(e)}')
            return render(request, 'home/login.html')
    
    else:
        return render(request, 'home/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')

def post_list(request):
    # Get all published and active blog posts
    posts = BlogPost.objects.filter(is_published=True, is_active=True).select_related('author', 'category')
    
    # Get all active categories for filtering
    categories = BlogCategory.objects.filter(is_active=True)
    
    # Filter by category if requested
    category_slug = request.GET.get('category')
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        posts = posts.filter(title__icontains=search_query)
    
    context = {
        'posts': posts,
        'categories': categories,
        'current_category': category_slug,
        'search_query': search_query,
    }
    
    return render(request, 'home/post_list.html', context)

def post_detail(request, slug):
    # Get the specific blog post by slug
    post = get_object_or_404(BlogPost, slug=slug, is_published=True, is_active=True)
    
    # Get related posts from the same category
    related_posts = BlogPost.objects.filter(
        category=post.category, 
        is_published=True, 
        is_active=True
    ).exclude(id=post.id)[:3]
    
    context = {
        'post': post,
        'related_posts': related_posts,
    }
    
    return render(request, 'home/post_detail.html', context)