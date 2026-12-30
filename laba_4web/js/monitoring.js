'use strict';

const noiseLevels = [
  42, 55, 61, 78, 83, 67, 49, 72, 91, 58, 64, 76,
  53, 47, 88, 69, 74, 82, 95, 51, 71, -1, 85, 63,
  79, 39, 141, 86
];
const warningLevel = 70;
const criticalLevel = 85;
const minValidLevel = 30;
const maxValidLevel = 130;

function isValidLevel(level, min, max) {
  return Number.isFinite(level) && level >= min && level <= max;
}

// Стрілкові функції: один параметр і кілька параметрів
const formatLevel = value => (value === null ? 'немає даних' : `${value} dB`);
const isAbove = (value, threshold) => value > threshold;

// Function Expression: підрахунок за категоріями (for...of + continue)
const countByCategory = function (data, warning, critical, min, max) {
  const result = { valid: 0, sum: 0, normal: 0, warning: 0, critical: 0 };
  for (const level of data) {
    if (!isValidLevel(level, min, max)) continue;
    result.valid += 1;
    result.sum += level;
    if (isAbove(level, critical)) result.critical += 1;
    else if (isAbove(level, warning)) result.warning += 1;
    else result.normal += 1;
  }
  return result;
};

function calculateAverage(sum, count) {
  return count === 0 ? null : sum / count;
}

function findMinimum(data, min, max) {
  let result = null;
  for (const level of data) {
    if (!isValidLevel(level, min, max)) continue;
    if (result === null || level < result) result = level;
  }
  return result;
}

function findMaximum(data, min, max) {
  let result = null;
  for (const level of data) {
    if (!isValidLevel(level, min, max)) continue;
    if (result === null || level > result) result = level;
  }
  return result;
}

// Function Declaration: перше критичне вимірювання (for + break)
function findFirstCritical(data, critical, min, max) {
  let found = null;
  for (let i = 0; i < data.length; i += 1) {
    if (isValidLevel(data[i], min, max) && isAbove(data[i], critical)) {
      found = { level: data[i], position: i + 1 };
      break;
    }
  }
  return found;
}

// Три безпечні вимірювання поспіль після критичного (while)
function findRecovery(data, firstCritical, warning, min, max) {
  if (firstCritical === null) return null;
  let index = firstCritical.position; // наступний елемент після критичного
  let streak = 0;
  while (index < data.length && streak < 3) {
    const level = data[index];
    streak = isValidLevel(level, min, max) && level <= warning ? streak + 1 : 0;
    index += 1;
  }
  return streak === 3 ? index : null;
}

// Перше коректне вимірювання (do...while)
function findFirstValid(data, min, max) {
  if (data.length === 0) return null;
  let index = 0;
  do {
    if (isValidLevel(data[index], min, max)) {
      return { level: data[index], position: index + 1 };
    }
    index += 1;
  } while (index < data.length);
  return null;
}

// counter — функція, передана як аргумент (callback)
function analyze(data, counter, warning, critical, min, max) {
  const counts = counter(data, warning, critical, min, max);
  const firstCritical = findFirstCritical(data, critical, min, max);
  return {
    total: data.length,
    counts,
    average: calculateAverage(counts.sum, counts.valid),
    minimum: findMinimum(data, min, max),
    maximum: findMaximum(data, min, max),
    firstValid: findFirstValid(data, min, max),
    firstCritical,
    recovery: findRecovery(data, firstCritical, warning, min, max)
  };
}

function printReport(data, stats, warning, critical, min, max) {
  const { counts, firstCritical, firstValid, recovery } = stats;
  const average = stats.average === null ? null : stats.average.toFixed(2);

  console.group('Акустична варта — звіт моніторингу');
  console.log(`Пороги: попередження > ${warning} dB; критичний рівень > ${critical} dB`);
  console.log(`Усього вимірювань: ${stats.total}`);
  console.log(`Коректних: ${counts.valid}`);
  console.log(`Некоректних: ${stats.total - counts.valid}`);
  console.table({
    'Без перевищення': { Кількість: counts.normal },
    'Попередження': { Кількість: counts.warning },
    'Критичні': { Кількість: counts.critical }
  });
  console.log(`Середній рівень: ${formatLevel(average)}`);
  console.log(`Мінімальний рівень: ${formatLevel(stats.minimum)}`);
  console.log(`Максимальний рівень: ${formatLevel(stats.maximum)}`);
  console.log(firstValid
    ? `Перше коректне вимірювання: ${firstValid.level} dB, позиція ${firstValid.position}`
    : 'Коректних вимірювань немає');
  console.log(firstCritical
    ? `Перше критичне вимірювання: ${firstCritical.level} dB, позиція ${firstCritical.position}`
    : 'Критичних вимірювань немає');
  console.log(`Відновлення (три безпечні поспіль): ${recovery === null ? 'не знайдено' : `позиція ${recovery}`}`);

  const exceeded = counts.warning + counts.critical;
  if (exceeded > 0) console.warn(`Поріг ${warning} dB перевищено у ${exceeded} вимірюваннях.`);

  for (let i = 0; i < data.length; i += 1) {
    if (!isValidLevel(data[i], min, max)) {
      console.error(`Некоректні дані: позиція ${i + 1} (${data[i]} dB)`);
    }
  }

  let conclusion = 'коректних даних для аналізу немає.';
  if (counts.valid > 0) {
    if (firstCritical === null) conclusion = 'критичних вимірювань не зафіксовано.';
    else {
      conclusion = `критичних вимірювань: ${counts.critical}; після першого з них стійке відновлення ${recovery === null ? 'не виявлено' : `настало на позиції ${recovery}`}.`;
    }
  }
  console.log(`Висновок: ${conclusion}`);
  console.groupEnd();
}

const report = analyze(noiseLevels, countByCategory, warningLevel, criticalLevel, minValidLevel, maxValidLevel);
printReport(noiseLevels, report, warningLevel, criticalLevel, minValidLevel, maxValidLevel);

// Перевірка на окремих наборах даних
console.groupCollapsed('Тестові набори');
const testSets = [[], [-1, 141], [70, 85, 86], [90, 60, 61, 80, 62, 63, 64]];
for (const set of testSets) {
  const stats = analyze(set, countByCategory, warningLevel, criticalLevel, minValidLevel, maxValidLevel);
  console.log(`[${set.join(', ')}]`, stats);
}
console.groupEnd();
