// =================================================================
// PACS WORKSTATION CORE - INTERACCIONES Y CONTROL DE TEMAS (TEMPORIZADO)
// =================================================================

document.addEventListener("DOMContentLoaded", () => {
    
    // -------------------------------------------------------------
    // GESTIÓN INTERACTIVA DE MODO CLARO / OSCURO
    // -------------------------------------------------------------
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeToggleIcon = document.getElementById('themeToggleIcon');
    const themeToggleText = document.getElementById('themeToggleText');
    
    // Recuperar el tema preferido guardado anteriormente
    const currentTheme = localStorage.getItem('theme') || 'light';
    if (currentTheme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
        actualizarInterfazBoton(true);
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            let isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            
            if (isDark) {
                document.documentElement.removeAttribute('data-theme');
                localStorage.setItem('theme', 'light');
                actualizarInterfazBoton(false);
            } else {
                document.documentElement.setAttribute('data-theme', 'dark');
                localStorage.setItem('theme', 'dark');
                actualizarInterfazBoton(true);
            }
        });
    }

    function actualizarInterfazBoton(isDark) {
        if (!themeToggleIcon || !themeToggleText) return;
        if (isDark) {
            themeToggleIcon.className = "bi bi-sun-fill text-warning";
            themeToggleText.innerText = "Modo Claro";
        } else {
            themeToggleIcon.className = "bi bi-moon-fill";
            themeToggleText.innerText = "Modo Oscuro";
        }
    }

    // -------------------------------------------------------------
    // LOGICA PRINCIPAL DEL VISOR PACS (ZOOM Y ARRASTRE)
    // -------------------------------------------------------------
    const contenedor = document.getElementById('contenedorPacs');
    const img = document.getElementById('placaMedica');
    const indicador = document.getElementById('indicadorZoom');
    
    let scale = 1;
    let isDragging = false;
    let startX, startY, translateX = 0, translateY = 0;

    if (!contenedor || !img) return;

    // Zoom por rueda de ratón
    contenedor.addEventListener('wheel', (e) => {
        e.preventDefault();
        const zoomFactor = 0.15;
        if (e.deltaY < 0) {
            if (scale < 6) scale += zoomFactor;
        } else {
            if (scale > 0.5) scale -= zoomFactor;
        }
        actualizarVisor();
    });

    // Inicio de arrastre
    img.addEventListener('mousedown', (e) => {
        e.preventDefault();
        isDragging = true;
        startX = e.clientX - translateX;
        startY = e.clientY - translateY;
    });

    window.addEventListener('mousemove', (e) => {
        if (!isDragging) return;
        translateX = e.clientX - startX;
        translateY = e.clientY - startY;
        actualizarVisor();
    });

    window.addEventListener('mouseup', () => { isDragging = false; });

    // Funciones globales para botones
    window.ajustarZoom = function(val) {
        scale = Math.max(0.5, Math.min(6, scale + val));
        actualizarVisor();
    };

    window.restaurarVisor = function() {
        scale = 1;
        translateX = 0;
        translateY = 0;
        actualizarVisor();
    };

    function actualizarVisor() {
        img.style.transform = `translate(${translateX}px, ${translateY}px) scale(${scale})`;
        if (indicador) {
            indicador.innerText = `ZOOM: ${Math.round(scale * 100)}%`;
        }
    }
});