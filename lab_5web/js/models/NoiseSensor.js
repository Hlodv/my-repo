import { NoiseMeasurement } from './NoiseMeasurement.js';

export const NOISE_LIMITS = Object.freeze({ normalMax: 55, warningMax: 70 });

export class NoiseSensor {
  constructor(id, district, location, noiseLevel) {
    if (!NoiseSensor.isValidNoiseLevel(noiseLevel)) {
      throw new Error(`Некоректний рівень шуму: ${noiseLevel}`);
    }
    this.id = id;
    this.district = district;
    this.location = location;
    this.noiseLevel = noiseLevel;
    this.measurements = [];
  }

  static isValidNoiseLevel(value) {
    return Number.isFinite(value) && value >= 0 && value <= 200;
  }

  static fromObject({ id, district, location, noiseLevel }) {
    if (!id || !district || !location) {
      throw new Error('Не вистачає даних датчика');
    }
    return new NoiseSensor(id, district, location, noiseLevel);
  }

  getStatus() {
    if (this.noiseLevel <= NOISE_LIMITS.normalMax) return 'normal';
    if (this.noiseLevel <= NOISE_LIMITS.warningMax) return 'warning';
    return 'critical';
  }

  updateNoiseLevel(value) {
    if (!NoiseSensor.isValidNoiseLevel(value)) {
      throw new Error(`Некоректний рівень шуму: ${value}`);
    }
    this.noiseLevel = value;
  }

  addMeasurement(measurement) {
    if (!(measurement instanceof NoiseMeasurement)) {
      throw new Error('Очікується об’єкт NoiseMeasurement');
    }
    this.updateNoiseLevel(measurement.value);
    this.measurements.push(measurement);
  }
}
