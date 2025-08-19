const starRating = document.getElementById('starRating');
const starRatingValue = document.getElementById('starRatingValue');

starRating.addEventListener('mouseover', (e) => {
    if (e.target.classList.contains('star')) {
        const value = e.target.dataset.value;
        highlightStars(value);
    }
});

starRating.addEventListener('mouseout', () => {
    highlightStars(starRatingValue.textContent);
});

starRating.addEventListener('click', (e) => {
    if (e.target.classList.contains('star')) {
        const value = e.target.dataset.value;
        starRatingValue.textContent = value;
        highlightStars(value);
    }
});

function highlightStars(value) {
    document.querySelectorAll('.star-rating .star').forEach((star, index) => {
        star.classList.toggle('active', index < value);
    });
}