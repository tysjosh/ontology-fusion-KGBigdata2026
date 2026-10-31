# Reproduction gates (POST HOC study)

Overall: **PASSED**

| gate | target | reproduced | abs diff | tolerance | passed |
|---|---|---|---|---|---|
| G1 | 0.6134137194792973 | 0.6134141617121842 | 4.422e-07 | 0.0001 | True |
| G2 | {'validation_text_sha256': None, 'w': 0.4} | {'w': 0.4} | 4.033e-07 | 1e-06 | True |
| G2b | prepared-file path scores (same run) | lookup path scores | 0.000e+00 | 1e-06 | True |
| G3a | {'point': 0.008130328340083865, 'ci95': [0.0038075551940810626, 0.01353139312587327]} | {'point': 0.008130328340083865, 'ci95': [0.0038075551940810626, 0.01353139312587327]} | 0.000e+00 | 1e-12 | True |
| G3b | {'point': 0.02708388623916783, 'ci95': [0.01999239241258235, 0.034444680009184825], 'n_defined': 735} | {'point': 0.02708388623916783, 'ci95': [0.01999239241258235, 0.034444680009184825], 'n_defined': 735} | 0.000e+00 | 1e-12 | True |
| G3c | 0.7813868575063643 | 0.7813868575063643 | 0.000e+00 | 1e-12 | True |

G1 max |Δ| over all 35 trial checkpoints: 1.548e-06

