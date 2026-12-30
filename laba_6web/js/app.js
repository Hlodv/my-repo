const sensors = [
  { id: 'NS-01', district: 'Галицький', location: 'просп. Свободи, 14', noiseLevel: 52, status: 'normal' },
  { id: 'NS-02', district: 'Франківський', location: 'вул. Наукова, 8', noiseLevel: 68, status: 'warning' },
  { id: 'NS-03', district: 'Шевченківський', location: 'просп. Чорновола, 21', noiseLevel: 83, status: 'critical' },
  { id: 'NS-04', district: 'Сихівський', location: 'вул. Зелена, 102', noiseLevel: 49, status: 'normal' },
  { id: 'NS-05', district: 'Личаківський', location: 'вул. Пасічна, 30', noiseLevel: 68, status: 'warning' },
  { id: 'NS-06', district: 'Залізничний', location: 'вул. Городоцька, 155', noiseLevel: 86, status: 'critical' }
];

const sensorList = document.querySelector('.sensor-list');
const districtFilter = document.querySelector('#district-filter');
const criticalFilter = document.querySelector('#critical-filter');

function createElement(tag, className, text) {
  const element = document.createElement(tag);
  element.classList.add(className);
  element.textContent = text;
  return element;
}

function createSensorCard(sensor) {
  const card = document.createElement('article');
  card.classList.add('sensor-card', `sensor-card--${sensor.status}`);

  const level = createElement('p', 'sensor-card__level', 'Рівень шуму: ');
  const value = document.createElement('strong');
  value.textContent = `${sensor.noiseLevel} дБ`;
  level.append(value);

  card.append(
    createElement('h3', 'sensor-card__title', sensor.id),
    createElement('span', 'sensor-card__status', sensor.status),
    createElement('p', 'sensor-card__district', `${sensor.district} район`),
    createElement('p', 'sensor-card__location', sensor.location),
    level
  );
  return card;
}

function renderSensors(sensorArray) {
  sensorList.replaceChildren();
  sensorArray.forEach(sensor => sensorList.append(createSensorCard(sensor)));
}

function applyFilters() {
  const selectedDistrict = districtFilter.value;
  const criticalOnly = criticalFilter.checked;

  const filteredSensors = sensors.filter(sensor => {
    const matchesDistrict = selectedDistrict === 'all' || sensor.district === selectedDistrict;
    const matchesStatus = !criticalOnly || sensor.status === 'critical';
    return matchesDistrict && matchesStatus;
  });

  renderSensors(filteredSensors);
}

districtFilter.addEventListener('change', applyFilters);
criticalFilter.addEventListener('change', applyFilters);
renderSensors(sensors);
