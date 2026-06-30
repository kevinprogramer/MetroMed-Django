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

    // Prefetch on hover (optimización)
    window.spaCache = {};
    document.body.addEventListener("mouseover", e => {
        if (e.target.matches("[data-spa-link]")) {
            const url = e.target.getAttribute("href");
            if (url && url !== '#' && !window.spaCache[url]) {
                const fetchUrl = url.includes('?') ? `${url}&spa=1` : `${url}?spa=1`;
                window.spaCache[url] = 'fetching'; // Marcador para no duplicar peticiones
                fetch(fetchUrl, { headers: { "X-Requested-With": "XMLHttpRequest" } })
                .then(r => r.text())
                .then(html => {
                    if (html) window.spaCache[url] = html;
                })
                .catch(err => delete window.spaCache[url]);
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
    if (window.spaCache && window.spaCache[url] && window.spaCache[url] !== 'fetching') {
        // Usar caché si está disponible para carga instantánea
        renderHtml(window.spaCache[url], url, pushState);
        return;
    }

    // Spinner de carga (Premium UI)
    document.getElementById("spa-content").innerHTML = `
        <div class="spa-loader animate-in">
            <div class="spinner-border" role="status">
                <span class="visually-hidden">Cargando...</span>
            </div>
        </div>
    `;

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
            if (window.spaCache) window.spaCache[url] = html;
            renderHtml(html, url, pushState);
        }
    })
    .catch(err => console.error("Error loading SPA content", err));
}

function renderHtml(html, url, pushState) {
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
    
    // Actualizar clase 'active' en el navbar
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === url) {
            link.classList.add('active');
        }
    });
}

function submitForm(url, method, formData) {
    const fetchUrl = url.includes('?') ? `${url}&spa=1` : `${url}?spa=1`;
    
    // Buscar botón de submit y agregar spinner
    const form = document.querySelector(`form[action="${url}"]`) || document.querySelector("form");
    let submitBtn = null;
    let originalBtnText = "";
    if (form) {
        submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            originalBtnText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Cargando...';
            submitBtn.disabled = true;
        }
    }
    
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
            // Limpiar caché de todas las vistas tras guardar formulario (por si hubo cambios en los datos)
            if (window.spaCache) window.spaCache = {};
            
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
    .catch(err => {
        console.error("Error submitting form", err);
        if (submitBtn) {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    });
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
