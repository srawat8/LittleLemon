(() => {
  const menuList = document.getElementById('menu-list');
  const menuStatus = document.getElementById('menu-status');
  const menuAdminLink = document.getElementById('menu-admin-link');
  const imageRoot = menuList.dataset.imageRoot;
  const foodImages = [
    { match: ['greek salad'], file: 'greek salad.jpg' },
    { match: ['bruschetta'], file: 'Bruschetta.jpg' },
    { match: ['salad'], file: 'salad.jpg' },
    { match: ['fish'], file: 'Grilled fish.jpg' },
    { match: ['grill', 'skewer'], file: 'Grill.jpg' },
    { match: ['pasta'], file: 'pasta.jpg' },
    { match: ['dessert', 'lemon'], file: 'lemon dessert.jpg' },
  ];

  fetch('/api/menu-items/')
    .then((response) => {
      if (!response.ok) throw new Error(`Menu request failed (${response.status}).`);
      return response.json();
    })
    .then((items) => {
      menuList.replaceChildren();
      if (items.length === 0) {
        menuStatus.textContent = 'No menu items have been added yet.';
        menuAdminLink.hidden = false;
        return;
      }
      menuAdminLink.hidden = true;
      items.forEach((item) => {
        const row = document.createElement('li');
        row.className = 'menu-card';

        const title = String(item.title);
        const normalizedTitle = title.toLowerCase();
        const matchingImage = foodImages.find(({ match }) =>
          match.some((keyword) => normalizedTitle.includes(keyword))
        );
        const image = document.createElement('img');
        image.className = 'menu-card-image';
        image.src = `${imageRoot}${encodeURIComponent(matchingImage?.file || 'restaurant food.jpg')}`;
        image.alt = title;
        image.loading = 'lazy';

        const details = document.createElement('div');
        details.className = 'menu-card-content';

        const heading = document.createElement('h2');
        heading.textContent = title;

        const price = document.createElement('p');
        price.className = 'menu-card-price';
        price.textContent = `Rs. ${Number(item.price).toFixed(2)}`;

        details.append(heading, price);
        row.append(image, details);
        menuList.appendChild(row);
      });
      menuStatus.textContent = '';
    })
    .catch(() => {
      menuStatus.textContent = 'The menu could not be loaded right now.';
    });
})();
