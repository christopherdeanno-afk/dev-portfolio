import { methodRef } from './registry.ts';

export interface BmrInputs {
  weight_kg: number;
  height_cm: number;
  age_years: number;
  sex: 'male' | 'female';
}

export const mifflinStJeor = ({ weight_kg, height_cm, age_years, sex }: BmrInputs) =>
  10 * weight_kg + 6.25 * height_cm - 5 * age_years + (sex === 'male' ? 5 : -161);

export const harrisBenedictRoza = ({ weight_kg, height_cm, age_years, sex }: BmrInputs) =>
  sex === 'male'
    ? 88.362 + 13.397 * weight_kg + 4.799 * height_cm - 5.677 * age_years
    : 447.593 + 9.247 * weight_kg + 3.098 * height_cm - 4.33 * age_years;

/** Population priors for resting expenditure. Reported side by side; neither is "the truth". */
export function bmrPriors(inputs: BmrInputs) {
  return [
    { ...methodRef('bmr_mifflin_st_jeor'), kcal_per_day: mifflinStJeor(inputs) },
    { ...methodRef('bmr_harris_benedict_roza'), kcal_per_day: harrisBenedictRoza(inputs) },
  ];
}

export function ageOn(birthDate: string, onDate: string): number {
  const b = new Date(birthDate + 'T00:00:00Z'), d = new Date(onDate + 'T00:00:00Z');
  let a = d.getUTCFullYear() - b.getUTCFullYear();
  if (d.getUTCMonth() < b.getUTCMonth() || (d.getUTCMonth() === b.getUTCMonth() && d.getUTCDate() < b.getUTCDate())) a--;
  return a;
}
