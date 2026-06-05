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

function sendTiming(page, action, element, duration) {
    fetch('/log-timing/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ page, action, element, duration })
    }).catch(e => console.warn('Timing log error:', e));
}

// Засекаем время входа на страницу
const pageName = document.body.getAttribute('data-page') || 
                 window.location.pathname.split('/')[1] || 'catalog';
let pageEnterTime = Date.now();

// При выгрузке страницы отправляем время пребывания
window.addEventListener('beforeunload', () => {
    let duration = (Date.now() - pageEnterTime) / 1000;
    sendTiming(pageName, 'exit', '', duration);
});

// Логируем фокус и потерю фокуса на полях ввода
document.querySelectorAll('input, textarea, select').forEach(field => {
    let focusTime = null;
    field.addEventListener('focus', () => {
        focusTime = Date.now();
        sendTiming(pageName, 'field_focus', field.id || field.name, 0);
    });
    field.addEventListener('blur', () => {
        if (focusTime) {
            let duration = (Date.now() - focusTime) / 1000;
            sendTiming(pageName, 'field_blur', field.id || field.name, duration);
            focusTime = null;
        }
    });
});