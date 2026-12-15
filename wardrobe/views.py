
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from django.conf import settings

from .forms import ClothingForm
from .models import Clothing, OutfitHistory
from .ai_utils import detect_clothing, generate_outfit_suggestions
import logging

logger = logging.getLogger(__name__)
# Login
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'wardrobe/login.html', {'form': form})


# Logout
def user_logout(request):
    logout(request)
    return redirect('home')


# Home Dashboard
def home(request):

    total_clothes = 0
    category_counts = []
    recent_clothes = []
    category_chart_data = []

    if request.user.is_authenticated:

        clothes = Clothing.objects.filter(user=request.user)

        total_clothes = clothes.count()

        category_counts = (
            clothes.values('category')
            .annotate(total=Count('id'))
            .order_by('category')
        )

        category_chart_data = list(category_counts)

        recent_clothes = clothes.order_by('-created_at')[:3]

    context = {
        'total_clothes': total_clothes,
        'category_counts': category_counts,
        'recent_clothes': recent_clothes,
        'category_chart_data': category_chart_data,
    }

    return render(request, 'wardrobe/home.html', context)


# Registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(request, 'wardrobe/register.html', {'form': form})


# Upload Clothes with AI Detection
@login_required
def upload_clothes(request):

    if request.method == 'POST':
        form = ClothingForm(request.POST, request.FILES)

        form.fields['category'].required = False
        form.fields['color'].required = False

        if form.is_valid():
            try:
                image_file = request.FILES.get('image')

                result = detect_clothing(image_file)

                clothing = form.save(commit=False)
                clothing.user = request.user
                clothing.category = result['category']
                clothing.color = result['color']
                clothing.save()

                return redirect('home')

            except Exception:
                return render(request, 'wardrobe/upload_clothes.html', {
                    'form': form,
                    'error': 'AI detection failed. Please try again.'
                })

    else:
        form = ClothingForm()

    return render(request, 'wardrobe/upload_clothes.html', {
        'form': form
    })


# My Wardrobe with Search, Filters and Sorting
@login_required
def my_wardrobe(request):

    category = request.GET.get('category', '')
    color = request.GET.get('color', '')
    search = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'newest')

    clothes = Clothing.objects.filter(user=request.user)

    # Category Filter
    if category:
        clothes = clothes.filter(category__iexact=category)

    # Color Filter
    if color:
        clothes = clothes.filter(color__icontains=color)

    # Search by Category or Color
    if search:
        clothes = clothes.filter(
            Q(category__icontains=search) |
            Q(color__icontains=search)
        )

    # Sorting
    if sort_by == 'oldest':
        clothes = clothes.order_by('created_at')

    elif sort_by == 'category':
        clothes = clothes.order_by('category')

    else:
        sort_by = 'newest'
        clothes = clothes.order_by('-created_at')

    context = {
        'clothes': clothes,
        'selected_category': category,
        'selected_color': color,
        'search': search,
        'sort_by': sort_by,

        'categories': Clothing.objects.filter(
            user=request.user
        ).values_list('category', flat=True).distinct(),

        'colors': Clothing.objects.filter(
            user=request.user
        ).values_list('color', flat=True).distinct()
    }

    return render(request, 'wardrobe/my_wardrobe.html', context)


# Delete Clothes
@login_required
@require_POST
def delete_clothes(request, id):

    clothing = get_object_or_404(
        Clothing,
        id=id,
        user=request.user
    )

    clothing.image.delete(save=False)
    clothing.delete()

    return redirect('my_wardrobe')


# Edit Clothes
@login_required
def edit_clothes(request, id):

    clothing = get_object_or_404(
        Clothing,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        form = ClothingForm(
            request.POST,
            request.FILES,
            instance=clothing
        )

        if form.is_valid():
            form.save()
            return redirect('my_wardrobe')

    else:
        form = ClothingForm(instance=clothing)

    return render(request, 'wardrobe/edit_clothes.html', {
        'form': form,
        'clothing': clothing
    })


# AI Outfit Suggestions with History Saving

@login_required
def outfit_suggestions(request):

    clothes = Clothing.objects.filter(user=request.user)

    occasion = request.GET.get('occasion')

    outfits = []
    error = None

    allowed_occasions = [
        'Casual',
        'Interview',
        'Office',
        'Party',
        'Wedding'
    ]

    if occasion in allowed_occasions:

        try:
            # Generate AI outfit suggestions
            ai_result = generate_outfit_suggestions(
                clothes,
                occasion
            )

            generated_outfits = ai_result.get('outfits', [])

            if not isinstance(generated_outfits, list):
                raise ValueError("Invalid AI response format")

            # Save plain JSON data before adding Django QuerySets
            if generated_outfits:
                try:
                    OutfitHistory.objects.create(
                        user=request.user,
                        occasion=occasion,
                        outfit_data=generated_outfits
                    )

                except Exception:
                    logger.exception(
                        "Unable to save outfit history for user %s",
                        request.user.id
                    )

            # Prepare outfits for displaying clothing images
            for outfit in generated_outfits:

                display_outfit = outfit.copy()

                outfit_items = Clothing.objects.filter(
                    user=request.user,
                    id__in=outfit.get('items', [])
                )

                display_outfit['clothes'] = outfit_items

                outfits.append(display_outfit)

            # Show message if no combinations are available
            if not outfits:
                error = (
                    "No suitable outfit combinations found. "
                    "Try adding more clothes to your wardrobe."
                )

        except Exception:
            logger.exception(
                "Error generating outfit suggestions for user %s",
                request.user.id
            )

            outfits = []

            error = (
                "AI service is temporarily unavailable. "
                "Please try again later."
            )

    context = {
        'clothes': clothes,
        'occasion': occasion,
        'outfits': outfits,
        'error': error
    }

    return render(
        request,
        'wardrobe/outfit_suggestions.html',
        context
    )



# Test Gemini API
@login_required
def test_gemini(request):

    if settings.GEMINI_API_KEY:
        message = "Gemini API key loaded successfully!"
    else:
        message = "Gemini API key not found. Check your .env file."

    return render(request, 'wardrobe/test_gemini.html', {
        'message': message
    })

# Outfit History
@login_required
def outfit_history(request):

    history = OutfitHistory.objects.filter(
        user=request.user
    ).order_by('-created_at')

    context = {
        'history': history
    }

    return render(
        request,
        'wardrobe/outfit_history.html',
        context
    )