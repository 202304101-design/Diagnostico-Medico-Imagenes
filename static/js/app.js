// Función para solicitar permiso y mostrar notificación de prueba
function solicitarPermisoNotificaciones() {
  if (!('Notification' in window)) {
    alert('Este navegador no soporta notificaciones.');
    return;
  }

  Notification.requestPermission().then(permission => {
    if (permission === 'granted') {
      console.log('Permiso de notificaciones concedido.');
      mostrarNotificacionPrueba();
    } else if (permission === 'denied') {
      console.warn('El usuario bloqueó las notificaciones.');
    }
  });
}

// Enviar notificación local/prueba usando el Service Worker
function mostrarNotificacionPrueba() {
  if (navigator.serviceWorker.controller) {
    navigator.serviceWorker.ready.then(registration => {
      registration.showNotification('Radio AI - Alerta Médica', {
        body: 'Notificación de prueba: El estudio radiológico ha sido procesado.',
        icon: '/static/icons/icono.png',
        badge: '/static/icons/icono.png',
        vibrate: [200, 100, 200]
      });
    });
  }
}