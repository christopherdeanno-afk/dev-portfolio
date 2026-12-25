/**
 * Methods Library. Every derived value produced by the app names the method (id + version)
 * that produced it. Methods are documented here so results are explainable and reproducible.
 * When a method changes behaviour, bump its version; never silently change an existing version.
 */
export interface MethodSpec {
  id: string;
  version: string;
  name: string;
  domain: 'weight' | 'energy' | 'statistics' | 'nutrition';
  equation: string;
  units: string;
  inputs: string[];
  assumptions: string[];
  limitations: string[];
  references: string[];
  added: string;
}

export const METHODS = {
  weight_trend_ewma: {
    id: 'weight_trend_ewma',
    version: '1.0.0',
    name: 'Exponentially smoothed weight trend',
    domain: 'weight',
    equation: 'T[d] = T[d-1] + α · (W[d] − T[d-1]), α = 0.1; days without a weight are linearly interpolated between neighbours before smoothing; T[first] = W[first].',
    units: 'lb (computed in kg internally)',
    inputs: ['daily morning weight (AM); PM-only days adjusted by the personal median PM−AM offset when ≥5 paired days exist'],
    assumptions: [
      'Day-to-day scale changes are dominated by water, gut content and glycogen, not tissue change.',
      'Morning (AM) weights are the most comparable daily measurement.',
    ],
    limitations: [
      'Lags real change by roughly 1/α ≈ 10 days.',
      'Large gaps are interpolated; trend values inside long gaps are marked as interpolated.',
      'Not a body-fat estimate.',
    ],
    references: [
      'Walker J. The Hacker’s Diet (2005 ed.), ch. "Signal and Noise" — exponentially smoothed moving average with 10% smoothing. https://www.fourmilab.ch/hackdiet/',
      'Brown RG. Smoothing, Forecasting and Prediction of Discrete Time Series. Prentice-Hall, 1963.',
    ],
    added: '2026-10-04',
  },
  weight_rate_ols: {
    id: 'weight_rate_ols',
    version: '1.0.0',
    name: 'Rate of weight change (ordinary least squares)',
    domain: 'statistics',
    equation: 'W[d] = a + b·d + ε; b = Σ(d−d̄)(W−W̄)/Σ(d−d̄)²; SE(b) = s/√Σ(d−d̄)²; 95% CI = b ± t(0.975, n−2)·SE(b). Reported per week (×7).',
    units: 'lb/week',
    inputs: ['morning weights in the window (PM-only days offset-adjusted as for the trend)'],
    assumptions: ['Change is approximately linear inside the window.', 'Residuals are independent (they are not perfectly: water retention is autocorrelated, so the CI is optimistic).'],
    limitations: ['Needs ≥5 weights; short windows are noisy.', 'CI understates uncertainty when residuals are autocorrelated.'],
    references: ['Draper NR, Smith H. Applied Regression Analysis, 3rd ed. Wiley, 1998, ch. 1–3.'],
    added: '2026-10-04',
  },
  pm_am_offset: {
    id: 'pm_am_offset',
    version: '1.0.0',
    name: 'Personal within-day weight offset',
    domain: 'weight',
    equation: 'offset = median over days with both readings of (last PM weight − first AM weight).',
    units: 'lb',
    inputs: ['days with both AM and PM weights'],
    assumptions: ['Within-day variation is reasonably stable for the person.'],
    limitations: ['Requires ≥5 paired days; varies with meal timing, sodium, and fluid intake.'],
    references: ['Descriptive statistic (median); no external model.'],
    added: '2026-10-04',
  },
  bmr_mifflin_st_jeor: {
    id: 'bmr_mifflin_st_jeor',
    version: '1.0.0',
    name: 'Mifflin–St Jeor resting energy expenditure',
    domain: 'energy',
    equation: 'REE = 10·W(kg) + 6.25·H(cm) − 5·A(y) + s; s = +5 (male), −161 (female).',
    units: 'kcal/day',
    inputs: ['weight (trend)', 'height', 'age', 'sex'],
    assumptions: ['Population equation derived from 498 healthy adults including people with obesity.'],
    limitations: ['Population prior only; individual error commonly ±10% or more, larger at very high BMI.', 'Does not use body composition.'],
    references: [
      'Mifflin MD, St Jeor ST, Hill LA, Scott BJ, Daugherty SA, Koh YO. A new predictive equation for resting energy expenditure in healthy individuals. Am J Clin Nutr. 1990;51(2):241-247.',
      'Frankenfield D, Roth-Yousey L, Compher C. Comparison of predictive equations for resting metabolic rate in healthy nonobese and obese adults: a systematic review. J Am Diet Assoc. 2005;105(5):775-789.',
    ],
    added: '2026-10-04',
  },
  bmr_harris_benedict_roza: {
    id: 'bmr_harris_benedict_roza',
    version: '1.0.0',
    name: 'Harris–Benedict (Roza & Shizgal revision)',
    domain: 'energy',
    equation: 'Male: 88.362 + 13.397·W + 4.799·H − 5.677·A; Female: 447.593 + 9.247·W + 3.098·H − 4.330·A (W kg, H cm, A years).',
    units: 'kcal/day',
    inputs: ['weight (trend)', 'height', 'age', 'sex'],
    assumptions: ['Population equation; re-derivation of the 1919 Harris–Benedict data.'],
    limitations: ['Tends to overestimate in obesity relative to Mifflin–St Jeor.', 'Population prior only.'],
    references: [
      'Roza AM, Shizgal HM. The Harris Benedict equation reevaluated: resting energy requirements and the body cell mass. Am J Clin Nutr. 1984;40(1):168-182.',
      'Harris JA, Benedict FG. A Biometric Study of Human Basal Metabolism. Proc Natl Acad Sci USA. 1918;4(12):370-373.',
    ],
    added: '2026-10-04',
  },
  daily_nutrition_sum: {
    id: 'daily_nutrition_sum',
    version: '1.0.0',
    name: 'Daily nutrient totals from food records',
    domain: 'nutrition',
    equation: 'Σ over meal items of grams/100 × nutrient per 100 g of the pinned food revision.',
    units: 'kcal, g, mg',
    inputs: ['meal items (grams resolved at entry)', 'food revision nutrient values'],
    assumptions: ['Database values represent the food eaten.'],
    limitations: ['Only as complete as logging; days not marked complete are flagged.', 'Foods with missing nutrient values are counted as missing, not zero.'],
    references: ['USDA FoodData Central. https://fdc.nal.usda.gov/'],
    added: '2026-10-04',
  },
} as const satisfies Record<string, MethodSpec>;

export type MethodId = keyof typeof METHODS;
export const methodRef = (id: MethodId) => ({ method: id, version: METHODS[id].version });
