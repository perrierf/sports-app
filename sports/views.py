from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .services import SportsDataService
from .models import UserProfile, Team, Sport

# Initialize our API service
service = SportsDataService()

def home(request):
    """
    Main homepage.
    Handles general news, search queries, and personalized feeds.
    """
    # 1. Determine Search Context
    news_query = request.GET.get('q') # Prioritize search bar
    
    # Context variables for specific data fetching
    schedule_query = news_query
    standings_query = news_query
    user_favorites = []
    
    if request.user.is_authenticated:
        # Get or create profile to be safe
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        user_favorites = profile.favorite_teams.all()
        
        # SMART LOGIC: If no manual search, use favorites for Schedule/Standings
        # This ensures logged-in users see relevant games/tables immediately
        if not news_query and user_favorites.exists():
            last_fav = user_favorites.last().name
            schedule_query = last_fav
            standings_query = last_fav
            # Optional: Also show news for this favorite if getting "general" news
            if not news_query:
                news_query = last_fav

    # 2. Fetch Data
    # We pass potentially different queries for news vs schedule to keep dashboard relevant
    schedule = service.get_schedule(query=schedule_query)
    standings = service.get_standings(query=standings_query)

    # 3. Fetch News
    if news_query:
        news = service.get_top_news(query=news_query)
        # If specific search yields nothing, fallback to general sports
        if not news:
            news = service.get_top_news()
    else:
        # Default view
        news = service.get_top_news()

    context = {
        'news': news,
        'schedule': schedule,
        'standings': standings,
        'user_favorites': user_favorites,
        'active_tab': 'home'
    }
    return render(request, 'home.html', context)

def tv_schedule(request):
    """View for the TV Schedule page"""
    query = request.GET.get('q')
    user_favorites = []
    
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_favorites = profile.favorite_teams.all()
        if not query and user_favorites.exists():
            query = user_favorites.last().name
            
    schedule = service.get_schedule(query=query)
    
    # Reuse home.html but we could hide other sections via CSS/Logic if desired
    # For now, we show the full dashboard but focused on schedule data
    context = {
        'news': [], # Optional: hide news or fetch it if you want
        'schedule': schedule,
        'standings': [],
        'user_favorites': user_favorites,
        'active_tab': 'schedule'
    }
    return render(request, 'home.html', context)

def standings_view(request):
    """View for the Standings page"""
    query = request.GET.get('q')
    user_favorites = []
    
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_favorites = profile.favorite_teams.all()
        if not query and user_favorites.exists():
            query = user_favorites.last().name
            
    standings = service.get_standings(query=query)
    
    context = {
        'news': [],
        'schedule': [],
        'standings': standings,
        'user_favorites': user_favorites,
        'active_tab': 'standings'
    }
    return render(request, 'home.html', context)

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def add_favorite(request):
    """
    Adds a team to the user's favorites.
    Creates the team in the DB if it doesn't exist.
    """
    if request.method == 'POST':
        team_name = request.POST.get('team_name')
        if team_name:
            # Create a default 'General' sport if it's missing (needed for ForeignKey)
            default_sport, _ = Sport.objects.get_or_create(
                name='General', 
                defaults={'api_id': 'general_sport'}
            )
            
            # Create/Get the team
            # We use the name as api_id here for simplicity
            team, created = Team.objects.get_or_create(
                name=team_name, 
                defaults={
                    'sport': default_sport,
                    'api_id': team_name.lower().replace(" ", "_")
                }
            )
            
            profile, _ = UserProfile.objects.get_or_create(user=request.user)
            profile.favorite_teams.add(team)
            
    return redirect('home')
