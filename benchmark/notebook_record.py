"""Verification and export step executed with the benchmark notebook variables."""
checks = []
reference_dir = ROOT / 'benchmark/results/reference-accc5624208f'
reference_available = (reference_dir / 'verification.json').exists()
if reference_available:
    verification = json.loads((reference_dir / 'verification.json').read_text())
    assert verification['failed'] == 0
    reference = pd.read_csv(reference_dir / 'contrasts.csv').set_index('comparison')
    for label, key in [('All eligible delivered reviews', 'primary_delivered_known_timing'),
                       ('Response after delivery', 'responses_on_or_after_delivery_timestamp')]:
        for col, old_col in [('late_reviews','n_group'), ('on_time_reviews','n_baseline'),
                             ('late_negative','negative_group'), ('on_time_negative','negative_baseline'),
                             ('late_rate','risk_group'), ('on_time_rate','risk_baseline'),
                             ('difference','risk_difference'), ('ci_low','ci_low'), ('ci_high','ci_high')]:
            actual_value, expected = contrasts.loc[label, col], reference.loc[key, old_col]
            checks.append({'measure': f'{label}: {col}', 'notebook': float(actual_value), 'reference': float(expected),
                           'pass': bool(np.isclose(actual_value, expected, rtol=1e-10, atol=1e-10))})
    population = pd.read_csv(reference_dir / 'population.csv').set_index('measure').value
    for name, value in [('valid_review_records', len(analysis)), ('negative_review_records', int(analysis.negative.sum())),
                        ('sample_orders', len(orders)), ('responses_before_delivery_timestamp', int(analysis.response_before_delivery.sum()))]:
        checks.append({'measure': name, 'notebook': float(value), 'reference': float(population[name]),
                       'pass': bool(np.isclose(value, population[name]))})
    # Check every plotted all-review group against the independently checked reference tables.
    old_groups = pd.read_csv(reference_dir / 'associations.csv', keep_default_na=False)
    mapping = {'delivery_group': 'lateness', 'delay_band': 'delay_band', 'order_status': 'order_status',
               'item_group': 'item_group', 'seller_group': 'seller_group', 'price_quartile': 'price_quartile',
               'freight_share_quartile': 'freight_share_quartile', 'category': 'category'}
    labels = {'1–7 days late': '1_to_7_days_late', '8+ days late': '8plus_days_late'}
    for feature, old_feature in mapping.items():
        calculated = rates(analysis, feature)
        for row in old_groups.loc[old_groups.feature.eq(old_feature)].to_dict('records'):
            label = next((k for k, v in labels.items() if v == row['group']), row['group'])
            for col, old_col in [('n_reviews', 'review_records'), ('n_orders', 'orders'),
                                 ('negative_reviews', 'negative_reviews'), ('negative_rate', 'negative_fraction')]:
                value, expected = calculated.loc[label, col], row[old_col]
                checks.append({'measure': f'{feature}/{label}: {col}', 'notebook': float(value),
                               'reference': float(expected), 'pass': bool(np.isclose(value, expected, rtol=1e-10, atol=1e-10))})
    check_table = pd.DataFrame(checks)
    assert check_table['pass'].all(), 'A mismatch needs investigation; do not silently replace notebook values.'
else:
    check_table = pd.DataFrame(columns=['measure', 'notebook', 'reference', 'pass'])
    print('Supporting reference is unavailable: analysis executed, cross-check NOT run.')
note('verify', 'Compare notebook calculations with the separately checked original-data reference',
     'Matching numbers do not establish causal validity or independent authorship.')

# Export the main tables behind the figures and interpretation, rather than long raw-data dumps.
export_rows = []
for cohort_name, data in [('all_reviews', analysis), ('delivered_known_timing', eligible), ('on_time_delivered', ontime)]:
    for feature in ['delivery_group', 'delay_band', 'order_status', 'item_group', 'seller_group',
                    'price_quartile', 'freight_share_quartile', 'category']:
        table = rates(data, feature).reset_index().rename(columns={feature: 'group'})
        table.insert(0, 'feature', feature); table.insert(0, 'cohort', cohort_name)
        export_rows.append(table)
associations = pd.concat(export_rows, ignore_index=True)
run_id = 'notebook-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:6]
OUT = ROOT / 'benchmark/notebook-results' / run_id
OUT.mkdir(parents=True, exist_ok=False)
for name, table in {'data-overview': overview, 'data-quality': quality,
                    'associations': associations, 'contrasts': contrasts.reset_index(),
                    'join-audit': pd.DataFrame(audit), 'verification': check_table,
                    'review-scores': score_counts.rename('review_records').rename_axis('score').reset_index(),
                    'complexity-delivery': complexity.reset_index()}.items():
    table.to_csv(OUT / f'{name}.csv', index=False)
note('report', 'Save the notebook tables and limitations for researcher review',
     'No experimental agent, model call or scenario is run by this notebook.')
with (OUT / 'decisions.jsonl').open('x') as f:
    for entry in decisions:
        f.write(json.dumps(entry) + '\n')
import matplotlib
provenance = {'created_utc': datetime.now(timezone.utc).isoformat(), 'preparation': manifest['preparation'],
              'sample_manifest_sha256': file_hash(ROOT / 'sample/manifest.json'), 'seed': SEED,
              'bootstrap_repetitions': 1000, 'bootstrap_unit': 'order', 'researcher_review': 'pending',
              'implementation_assistance': 'Codex', 'model_calls': 0, 'scenarios_run': False,
              'environment': {'python': platform.python_version(), 'pandas': pd.__version__,
                              'numpy': np.__version__, 'matplotlib': matplotlib.__version__},
              'reference_crosscheck_run': reference_available, 'crosschecks': len(checks),
              'reference_directory': str(reference_dir.relative_to(ROOT)),
              'quartile_cutoffs': cutoffs, 'outputs_sha256': {p.name: file_hash(p) for p in OUT.iterdir()}}
(OUT / 'manifest.json').write_text(json.dumps(provenance, indent=2) + '\n')
