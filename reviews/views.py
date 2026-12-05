
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Review
from .forms import ReviewForm


def review_list(request):
    reviews = Review.objects.select_related("author").all()

    user_review = None

    if request.user.is_authenticated:
        user_review = Review.objects.filter(
            author=request.user
        ).first()

    return render(request, "reviews/review_list.html", {
        "reviews": reviews,
        "reviews_count": reviews.count(),
        "user_review": user_review,
    })


@login_required
def review_create(request):
    existing_review = Review.objects.filter(
        author=request.user
    ).first()

    if existing_review:
        return redirect("review_edit", pk=existing_review.pk)

    if request.method == "POST":
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.save()

            messages.success(request, "Дякуємо за відгук!")
            return redirect("review_list")
    else:
        form = ReviewForm()

    return render(request, "reviews/review_form.html", {
        "form": form,
        "page_title": "Залишити відгук"
    })


@login_required
def review_edit(request, pk):
    review = get_object_or_404(Review, pk=pk)

    if review.author != request.user and not request.user.is_staff:
        messages.error(request, "Немає прав редагувати цей відгук.")
        return redirect("review_list")

    if request.method == "POST":
        form = ReviewForm(request.POST, instance=review)

        if form.is_valid():
            form.save()
            messages.success(request, "Відгук оновлено.")
            return redirect("review_list")
    else:
        form = ReviewForm(instance=review)

    return render(request, "reviews/review_form.html", {
        "form": form,
        "page_title": "Редагувати відгук"
    })


@login_required
@require_POST
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk)

    if review.author != request.user and not request.user.is_staff:
        messages.error(request, "Немає прав видаляти цей відгук.")
        return redirect("review_list")

    review.delete()
    messages.success(request, "Відгук видалено.")

    return redirect("review_list")
