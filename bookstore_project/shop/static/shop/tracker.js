let startTime = Date.now();
let errorCount = 0;

document.getElementById('order-form').addEventListener('submit', function(e) {
    e.preventDefault();
    let phone = document.getElementById('phone').value;
    // Простая проверка телефона (можно менять)
    if (!phone.match(/^(\+7|8)?[\s\-]?\(?[0-9]{3}\)?[\s\-]?[0-9]{3}[\s\-]?[0-9]{2}[\s\-]?[0-9]{2}$/)) {
        errorCount++;
        alert('Введите корректный номер телефона');
        return;
    }
    let endTime = Date.now();
    let timeSpent = (endTime - startTime) / 1000;
    fetch('/log-metrics/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            task_time: timeSpent,
            errors: errorCount,
            completed: true
        })
    }).then(() => {
        alert('Спасибо! Заказ оформлен.');
        // Можно перенаправить на другую страницу:
        // window.location.href = '/success/';
    });
});

function logError(page, element, errorType, errorMessage) {
    fetch('/log-error/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')  // нужна функция для получения CSRF
        },
        body: JSON.stringify({
            page: page,
            element: element,
            error_type: errorType,
            error_message: errorMessage
        })
    }).catch(err => console.warn('Не удалось записать ошибку', err));
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}