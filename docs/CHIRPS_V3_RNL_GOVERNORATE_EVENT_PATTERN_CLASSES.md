# Rule-based cross-definition pattern audit

## Scope and method

This audit converts the existing seasonal-precipitation-adjusted OLS slopes for 14 OCHA/HDX ADM1 governorates into transparent directional pattern classes. It reuses the 24-season (2001-02 through 2024-25) trend estimates and four event definitions (0.1, 1, and 5 mm/day consecutive thresholds, plus the 1 mm/day one-day-gap bridge). No new model is fitted.

For each of five indicators (event count, longest dry spell, top-event share, wet-day frequency and mean event duration), the direction is summarized across the four definitions. A direction is considered **definition-consistent** if at least three of four adjusted slopes share its sign. The map classes are based on count/share/dry-spell signs only: (a) consistent concentration + dry-spell lengthening, when count declines, top-event share increases, and dry-spell lengthening each hold in at least 3/4 definitions; (b) consistent concentration (dry-spell mixed), when count decline and top-share increase hold but dry-spell direction does not; (c) event-count decline only, when count declines but the concentration pair is not met; (d) opposing event-count pattern, when count increases in at least 3/4 definitions; (e) mixed/definition-sensitive otherwise. The categories are descriptive decision rules, not significance labels or typologies validated against observed impacts.

## Results

The four-definition directional audit identifies a consistent concentration + dry-spell lengthening pattern in six governorates (Al-Hasakeh, Ar-Raqqa, Damascus, Deir-ez-Zor, Hama, Homs). Four governorates fall in the consistent concentration category with dry-spell directions mixed (Aleppo, Idleb, Quneitra, Tartous). As-Sweida, Dar'a and Rural Damascus show opposing event-count patterns under the rule, while Lattakia is mixed/definition-sensitive. The rule is intentionally narrow; it does not rank severity or imply causal climate change.

## Limitations

The estimates are conditional on seasonal precipitation totals derived from the same CHIRPS v3 RNL source as the event metrics, and the daily series is ERA5-driven disaggregation of pentadal CHIRPS totals. The 24-season OLS slopes are descriptive; no significance testing or gauge validation is represented by these classes. Spatial dependence, cell-centre governorate assignment, cosine-latitude weights, censored events at season boundaries and sensitivity to the four event definitions remain important. The map is a directional summary, not an impact map or hazard forecast.
