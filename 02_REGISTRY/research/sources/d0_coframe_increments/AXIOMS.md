# Проверка зависимостей Lean для [восстановления метрики](INCREMENTS_RU.md)

В отдельном каталоге сборки из корня репозитория выполнены команды

```bash
python3 -B tools/lean_task_build.py narrow D0.Condensed.IncrementMetric
(
cd 03_FORMALIZATION
LEAN_NUM_THREADS=1 lake env lean --stdin <<'LEAN'
import D0.Condensed.IncrementMetric
open D0.Condensed.IncrementMetric
#print axioms Data.finite_read
#print axioms Data.pull_stage
#print axioms Data.pull_endpoint
#print axioms Data.telescope
#print axioms measure_limit
#print axioms Golden.diff
#print axioms Golden.visible_even
#print axioms Golden.odd_iff
#print axioms Golden.metric_read
#print axioms Golden.metric_limit
#print axioms Data.uniform_iff_total_continuous
#print axioms Data.tail_error
#print axioms Data.uniform_stage
#print axioms Data.forced_reading
#print axioms Data.minimax_iff
#print axioms Data.reachable_iff
#print axioms Data.euclidean
#print axioms Data.segment
#print axioms Data.budget_limit
#print axioms Data.sharp_limit
#print axioms Data.sharp_iff
#print axioms Controls.singular_first
#print axioms Controls.first_step
#print axioms Controls.escaping_field
#print axioms Archive.bounded_iff
#print axioms Archive.comparison_limit
#print axioms Archive.forced_comparison
#print axioms Archive.fewer_than_ten
#print axioms Archive.uncalibrated
#print axioms Archive.example_geometry
#print axioms Archive.sample_attains
#print axioms Archive.archive_accuracy
#print axioms Archive.no_exact_stage
#print axioms Archive.representation_iff
#print axioms Archive.measured_limit
#print axioms Archive.Missing.edge_iff
#print axioms Archive.Missing.stabilizes
#print axioms Archive.Missing.discontinuous
#print axioms Archive.instrument_injective
#print axioms Archive.example_instrument
#print axioms Archive.residue_iff
#print axioms Archive.exact_iff
#print axioms Archive.experiment
#print axioms Archive.Possible.fits
#print axioms Archive.Fits.possible
#print axioms Archive.possible_iff
#print axioms Archive.prediction_iff
#print axioms Archive.measured_box
#print axioms Archive.attain_risk
#print axioms Archive.risk_pos
#print axioms Archive.calibrated_minimax
#print axioms Archive.calibrated_forced
#print axioms Archive.no_exact_forecast
#print axioms Archive.example_risk
LEAN
)
```

Все 54 запроса дали только стандартные `propext`, `Classical.choice` и
`Quot.sound`. Вывод ниже относится к импортированным доказательствам.
Проверка не устанавливает физическую реализуемость протокола.

```text
'D0.Condensed.IncrementMetric.Data.finite_read' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.pull_stage' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.pull_endpoint' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.telescope' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.measure_limit' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Golden.diff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Golden.visible_even' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Golden.odd_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Golden.metric_read' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Golden.metric_limit' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.uniform_iff_total_continuous' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'D0.Condensed.IncrementMetric.Data.tail_error' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.uniform_stage' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.forced_reading' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.minimax_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.reachable_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.euclidean' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.segment' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.budget_limit' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.sharp_limit' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Data.sharp_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Controls.singular_first' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Controls.first_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Controls.escaping_field' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.bounded_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.comparison_limit' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.forced_comparison' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.fewer_than_ten' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.uncalibrated' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.example_geometry' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.sample_attains' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.archive_accuracy' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.no_exact_stage' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.representation_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.measured_limit' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.Missing.edge_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.Missing.stabilizes' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.Missing.discontinuous' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.instrument_injective' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.example_instrument' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.residue_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.exact_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.experiment' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.Possible.fits' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.Fits.possible' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.possible_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.prediction_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.measured_box' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.attain_risk' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.risk_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.calibrated_minimax' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.calibrated_forced' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.no_exact_forecast' depends on axioms: [propext, Classical.choice, Quot.sound]
'D0.Condensed.IncrementMetric.Archive.example_risk' depends on axioms: [propext, Classical.choice, Quot.sound]
```
