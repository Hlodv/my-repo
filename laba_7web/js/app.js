// Замініть на адресу свого проєкту MockAPI
const API_URL = 'YOUR_MOCKAPI_URL/api/v1/sensors';

const container = document.querySelector('#sensors-list');

function renderSensors(sensors) {
  container.replaceChildren();

  sensors.forEach(sensor => {
    const card = document.createElement('article');
    card.classList.add('sensor-card', `sensor-card--${sensor.status}`);

    const title = document.createElement('h3');
    title.textContent = sensor.name;
    card.append(title);

    const lines = [
      `Район: ${sensor.district}`,
      `Рівень шуму: ${sensor.noiseLevel} дБ`,
      `Статус: ${sensor.status}`
    ];
    lines.forEach(text => {
      const paragraph = document.createElement('p');
      paragraph.textContent = text;
      card.append(paragraph);
    });

    container.append(card);
  });
}

async function loadSensors() {
  try {
    const response = await fetch(API_URL);
    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }
    const sensors = await response.json();
    renderSensors(sensors);
  } catch (error) {
    console.error('Не вдалося завантажити сенсори:', error);
    container.textContent = 'Не вдалося завантажити дані.';
  }
}

loadSensors();
