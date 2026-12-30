import { NoiseSensor } from './models/NoiseSensor.js';
import { NoiseMeasurement } from './models/NoiseMeasurement.js';
import { MobileNoiseSensor } from './models/MobileNoiseSensor.js';
import { MonitoringSystem } from './services/MonitoringSystem.js';

const sensorsData = [
  { id: 'NS-01', district: 'Галицький', location: 'просп. Свободи', noiseLevel: 58 },
  { id: 'NS-02', district: 'Франківський', location: 'вул. Наукова', noiseLevel: 74 },
  { id: 'NS-03', district: 'Шевченківський', location: 'просп. Чорновола', noiseLevel: 83 }
];

const system = new MonitoringSystem();
sensorsData
  .map(data => NoiseSensor.fromObject(data))
  .forEach(sensor => system.addSensor(sensor));

// Представлення: HTML не є відповідальністю класу датчика
function renderSensorCard(sensor) {
  const status = sensor.getStatus();
  const card = document.createElement('article');
  card.className = `sensor-card ${status}`;
  card.innerHTML = `<h3>${sensor.id}</h3>
    <p>Район: ${sensor.district}</p>
    <p>Адреса: ${sensor.location}</p>
    <p>Рівень шуму: <b>${sensor.noiseLevel} dB</b></p>
    <p>Статус: ${status}</p>`;
  return card;
}

function render() {
  document.querySelector('#sensor-list').replaceChildren(...system.sensors.map(renderSensorCard));
  document.querySelector('#summary').textContent =
    `Середній рівень: ${system.getAverageNoiseLevel().toFixed(2)} dB. Критичних датчиків: ${system.getCriticalSensors().length}.`;
}

const demoLevels = [52, 76, 64];
let step = 0;
document.querySelector('#measure').addEventListener('click', () => {
  const value = demoLevels[step % demoLevels.length];
  system.findSensorById('NS-01').addMeasurement(new NoiseMeasurement(value));
  step += 1;
  render();
});

render();

// Консольні перевірки
const [sensorA, sensorB] = system.sensors;
console.log('Спільний метод:', sensorA.getStatus === sensorB.getStatus);
console.log('noiseLevel власна:', Object.hasOwn(sensorA, 'noiseLevel'));
console.log('getStatus власна:', Object.hasOwn(sensorA, 'getStatus'));
console.log('Пошук NS-02:', system.findSensorById('NS-02'));
console.log('Галицький район:', system.getSensorsByDistrict('Галицький'));
console.log('Критичні:', system.getCriticalSensors());

const mobile = new MobileNoiseSensor('MS-01', 'Сихівський', 'просп. Червоної Калини', 49, 15);
console.log('Мобільний датчик:', mobile.getStatus(), 'потрібна зарядка:', mobile.needsCharging());
