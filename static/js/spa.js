document.addEventListener("DOMContentLoaded", () => {
    // Intercept clicks on SPA links
    document.body.addEventListener("click", e => {
        if (e.target.matches("[data-spa-link]")) {
            e.preventDefault();
            const url = e.target.getAttribute("href");
            if (url && url !== '#') {
                loadPage(url);
            }
        }
    });

    // Intercept SPA form submissions
    document.body.addEventListener("submit", e => {
        if (e.target.matches("[data-spa-form]")) {
            e.preventDefault();
            const form = e.target;
            const url = form.getAttribute("action") || window.location.href;
            const method = form.getAttribute("method") || "POST";
            const formData = new FormData(form);
            
            submitForm(url, method, formData);
        }
    });

    window.addEventListener("popstate", e => {
        if (e.state && e.state.url) {
            loadContent(e.state.url, false);
        }
    });
});

function loadPage(url) {
    loadContent(url, true);
}

function loadContent(url, pushState) {
    // Add ?spa=1 to URL to tell Django to return partial template
    const fetchUrl = url.includes('?') ? `${url}&spa=1` : `${url}?spa=1`;
    
    fetch(fetchUrl, {
        headers: {
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(response => {
        if (response.redirected) {
            window.location.href = response.url; // Handle full redirects (e.g. login)
            return null;
        }
        return response.text();
    })
    .then(html => {
        if (html) {
            document.getElementById("spa-content").innerHTML = html;
            if (pushState) {
                history.pushState({url: url}, "", url);
            }
            
            // Execute scripts inside the new content
            const scripts = document.getElementById("spa-content").querySelectorAll("script");
            scripts.forEach(oldScript => {
                const newScript = document.createElement("script");
                Array.from(oldScript.attributes).forEach(attr => newScript.setAttribute(attr.name, attr.value));
                newScript.appendChild(document.createTextNode(oldScript.innerHTML));
                oldScript.parentNode.replaceChild(newScript, oldScript);
            });
            // Re-initialize bootstrap components if any
        }
    })
    .catch(err => console.error("Error loading SPA content", err));
}

function submitForm(url, method, formData) {
    const fetchUrl = url.includes('?') ? `${url}&spa=1` : `${url}?spa=1`;
    
    fetch(fetchUrl, {
        method: method,
        body: formData,
        headers: {
            "X-Requested-With": "XMLHttpRequest",
            "X-CSRFToken": getCookie("csrftoken")
        }
    })
    .then(response => {
        if (response.redirected) {
            // Full reload for success actions to trigger messages
            window.location.href = response.url; 
            return null;
        }
        return response.text();
    })
    .then(html => {
        if (html) {
            document.getElementById("spa-content").innerHTML = html;
            const scripts = document.getElementById("spa-content").querySelectorAll("script");
            scripts.forEach(oldScript => {
                const newScript = document.createElement("script");
                Array.from(oldScript.attributes).forEach(attr => newScript.setAttribute(attr.name, attr.value));
                newScript.appendChild(document.createTextNode(oldScript.innerHTML));
                oldScript.parentNode.replaceChild(newScript, oldScript);
            });
        }
    })
    .catch(err => console.error("Error submitting form", err));
}

// Helper to get CSRF token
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
