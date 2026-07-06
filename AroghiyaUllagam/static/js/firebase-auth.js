import { auth } from "./firebase-config.js";
import { signInWithEmailAndPassword, onAuthStateChanged, getIdToken } from "https://www.gstatic.com/firebasejs/9.22.0/firebase-auth.js";

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('firebase-login-form');
  const btn = document.querySelector('.btn-login');

  if (!form) return;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    btn.textContent = 'Signing in…';
    btn.disabled = true;

    const email = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;

    try {
      const userCredential = await signInWithEmailAndPassword(auth, email, password);
      const idToken = await getIdToken(userCredential.user, /* forceRefresh */ true);
      const res = await fetch('/firebase_login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ idToken }),
      });
      const data = await res.json();
      if (data.success) {
        window.location.href = '/billing';
        return;
      }
      throw new Error(data.error || 'Firebase login failed');
    } catch (error) {
      const serverError = document.querySelector('.alert-error');
      if (serverError) {
        serverError.textContent = error.message;
      } else {
        const alertBox = document.createElement('div');
        alertBox.className = 'alert-error';
        alertBox.textContent = error.message;
        form.parentElement.insertBefore(alertBox, form);
      }
      btn.textContent = 'Sign In';
      btn.disabled = false;
    }
  });
});
