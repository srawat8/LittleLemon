(() => {
  const authStatus = document.getElementById('auth-status');
  const authForms = document.getElementById('auth-forms');
  const logoutButton = document.getElementById('logout-button');
  const reservationSection = document.getElementById('reservation-section');
  const bookingStatus = document.getElementById('booking-status');
  let csrfToken = document.querySelector('#login-form [name=csrfmiddlewaretoken]').value;

  const showError = async (response) => {
    const body = await response.json().catch(() => ({}));
    const message = Object.values(body).flat().join(' ');
    throw new Error(message || `Request failed (${response.status}).`);
  };

  const updateCsrfToken = (token) => {
    csrfToken = token;
    document.querySelectorAll('[name=csrfmiddlewaretoken]').forEach((input) => {
      input.value = token;
    });
  };

  const setSignedIn = (username, token) => {
    updateCsrfToken(token);
    authStatus.textContent = `Signed in as ${username}.`;
    reservationSection.hidden = false;
    authForms.hidden = true;
    logoutButton.hidden = false;
  };

  const setSignedOut = (message, token) => {
    updateCsrfToken(token);
    reservationSection.hidden = true;
    authForms.hidden = false;
    logoutButton.hidden = true;
    authStatus.textContent = message;
  };

  document.getElementById('login-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try {
      const response = await fetch('/web/login/', {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfToken },
        body: form,
      });
      if (!response.ok) await showError(response);
      const result = await response.json();
      setSignedIn(result.username, result.csrf_token);
    } catch (error) {
      authStatus.textContent = error.message;
    }
  });

  document.getElementById('register-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    form.delete('csrfmiddlewaretoken');
    try {
      const response = await fetch('/auth/users/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify(Object.fromEntries(form)),
      });
      if (!response.ok) await showError(response);
      formElement.reset();
      authStatus.textContent = 'Account created. Please sign in to make a reservation.';
    } catch (error) {
      authStatus.textContent = error.message;
    }
  });

  logoutButton.addEventListener('click', async () => {
    try {
      const response = await fetch('/web/logout/', {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfToken },
      });
      if (!response.ok) await showError(response);
      const result = await response.json();
      setSignedOut('You are signed out.', result.csrf_token);
    } catch (error) {
      authStatus.textContent = error.message;
    }
  });

  document.getElementById('booking-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    const bookingDate = new Date(form.get('booking_date'));
    const body = {
      name: form.get('name'),
      no_of_guests: Number(form.get('no_of_guests')),
      booking_date: bookingDate.toISOString(),
    };
    try {
      const response = await fetch('/api/bookings/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify(body),
      });
      if (response.status === 401) {
        setSignedOut('Your sign-in has expired. Please sign in again.', csrfToken);
        return;
      }
      if (!response.ok) await showError(response);
      bookingStatus.textContent = 'Your table is reserved. Thank you!';
      formElement.reset();
    } catch (error) {
      bookingStatus.textContent = error.message;
    }
  });

  sessionStorage.removeItem('little-lemon-api-token');
  fetch('/web/session/')
    .then(async (response) => {
      if (response.status === 401) return null;
      if (!response.ok) await showError(response);
      return response.json();
    })
    .then((session) => {
      if (session) setSignedIn(session.username, session.csrf_token);
    })
    .catch((error) => {
      authStatus.textContent = error.message;
    });
})();
