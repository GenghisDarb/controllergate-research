"""Post-result descriptive duplicate check; no p-values or dimension selection."""
from pathlib import Path
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent
input_path = HERE / 'INPUT_LADDER.json'
rows = json.loads(input_path.read_text())['rows']
groups = {}
for i, row in enumerate(rows):
    groups.setdefault((row['value'], row['sigma']), []).append(i)
duplicate_groups = [idx for idx in groups.values() if len(idx) > 1]
deduplicated = [rows[idx[0]] for idx in groups.values()]
checks = []
for label, selected in [('historical_input', rows), ('one_copy_per_identical_numeric_pair', deduplicated)]:
    a = [math.log(x['value']) for x in selected]
    b = [math.log(x['sigma']) for x in selected]
    omega = a + b
    m = len(a)
    linear = math.sqrt(sum((omega[i + m] - omega[i]) ** 2 for i in range(m)) / m)
    cyclic = math.sqrt(sum((omega[(i + m) % (2*m)] - omega[i]) ** 2 for i in range(2*m)) / (2*m))
    paired = math.sqrt(sum(math.log(x['sigma'] / x['value']) ** 2 for x in selected) / m)
    assert math.isclose(linear, paired, abs_tol=1e-12) and math.isclose(cyclic, paired, abs_tol=1e-12)
    checks.append({'construction': label, 'labeled_rows': m, 'encoded_length': 2*m,
                   'half_length_lag': m, 'linear_RMS': linear, 'cyclic_RMS': cyclic,
                   'paired_relative_uncertainty_RMS': paired})
result = {'sequence': 'Post-result descriptive sensitivity requested during independent review; not in original freeze',
          'input_sha256': hashlib.sha256(input_path.read_bytes()).hexdigest(),
          'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'identical_numeric_pair_groups': [[rows[i]['name'] for i in idx] for idx in duplicate_groups],
          'checks': checks,
          'scope': 'Numeric duplication and exact half-length identity only. No covariance model, new p-value, independent-constant count, or selection of physical dimensionality is inferred. All original comparison results remain unchanged.'}
(HERE/'PAIRED_INPUT_SENSITIVITY.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
