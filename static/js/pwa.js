// Register service worker for PWA functionality
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/service-worker.js')
      .then((registration) => {
        console.log('Service Worker registered with scope:', registration.scope);
      })
      .catch((error) => {
        console.error('Service Worker registration failed:', error);
      });
  });
}

// Cache form data in case of offline submission
function storeFormDataForSync(formData) {
  // In a real app, this would store the form data in IndexedDB
  // and then trigger a background sync
  if ('serviceWorker' in navigator && 'SyncManager' in window) {
    navigator.serviceWorker.ready
      .then(registration => {
        // Store the form data
        localStorage.setItem('offlineFormData', JSON.stringify(formData));
        // Request background sync
        registration.sync.register('sync-form-data');
      })
      .catch(err => console.error('Background sync registration failed:', err));
  }
}

// Handle the "Add to Home Screen" feature
let deferredPrompt;

window.addEventListener('beforeinstallprompt', (e) => {
  // Prevent the mini-infobar from appearing on mobile
  e.preventDefault();
  // Stash the event so it can be triggered later
  deferredPrompt = e;
  
  // Show the install toast after a short delay (3 seconds)
  setTimeout(() => {
    const installToast = document.getElementById('install-toast');
    if (installToast) {
      const bsToast = new bootstrap.Toast(installToast, { autohide: false });
      bsToast.show();
      
      // Add event listener to the install button
      const installButton = document.getElementById('install-button');
      if (installButton) {
        installButton.addEventListener('click', () => {
          // Show the install prompt
          deferredPrompt.prompt();
          // Wait for the user to respond to the prompt
          deferredPrompt.userChoice.then((choiceResult) => {
            if (choiceResult.outcome === 'accepted') {
              console.log('User accepted the install prompt');
            } else {
              console.log('User dismissed the install prompt');
            }
            // Clear the saved prompt since it can't be used again
            deferredPrompt = null;
            // Hide the toast
            bsToast.hide();
          });
        });
      }
    }
  }, 3000);
});

// Listen for app installed event
window.addEventListener('appinstalled', (evt) => {
  console.log('Application was installed');
  // Hide the install button after successful installation
  const installButton = document.getElementById('install-button');
  if (installButton) {
    installButton.style.display = 'none';
  }
});
