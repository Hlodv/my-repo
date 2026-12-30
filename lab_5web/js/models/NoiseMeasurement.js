export class NoiseMeasurement {
  constructor(value, measuredAt = new Date()) {
    this.value = value;
    this.measuredAt = measuredAt;
  }

  toString() {
    return `${this.value} dB (${this.measuredAt.toLocaleTimeString('uk-UA')})`;
  }
}
