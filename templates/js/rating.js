// Делегирование: ловим клик по ЛЮБОМУ элементу внутри .rating-buttons
document.addEventListener('click', function(e) {
    // Находим БЛИЖАЙШУЮ кнопку лайка/дизлайка
    const button = e.target.closest('.rating-btn--up, .rating-btn--down');
    if (!button) return;  // не кнопка — выходим

    e.preventDefault();

    const value = parseInt(button.dataset.value);
    const postId = parseInt(button.dataset.post);
    const container = button.closest('.rating-buttons');
    const sumElement = container.querySelector('.rating-sum');

    // Защита от NaN
    if (isNaN(value) || isNaN(postId)) {
        console.error('Некорректные данные:', { value, postId });
        return;
    }

    const formData = new FormData();
    formData.append('post_id', postId);
    formData.append('value', value);

    fetch('/rating/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrftoken,
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: formData
    })
    .then(response => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
    })
    .then(data => {
        if (sumElement) {
            sumElement.textContent = data.rating_sum;
        }
    })
    .catch(error => {
        console.error('Ошибка:', error);
        alert('Не удалось отправить оценку');
    });
});