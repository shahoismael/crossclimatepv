# Supporting tables

**Table S1. Wilcoxon signed-rank tests of same-archive against transferred skill scores one step ahead, relative to persistence. p values are corrected with the Holm-Bonferroni method.**

| Model | Test archive | Sites | Same archive | Transferred | Rank-biserial correlation | Corrected p |
|---|---|---|---|---|---|---|
| MLP | HKUST | 37 | 0.064 | 0.002 | 1.00 | <0.001 |
| MLP | Ausgrid | 299 | 0.145 | 0.063 | 0.97 | <0.001 |
| MLP | PVDAQ | 8 | 0.116 | 0.019 | 1.00 | 0.031 |
| LSTM | HKUST | 37 | 0.067 | −0.006 | 1.00 | <0.001 |
| LSTM | Ausgrid | 299 | 0.167 | 0.023 | 1.00 | <0.001 |
| LSTM | PVDAQ | 8 | 0.115 | −0.008 | 1.00 | 0.031 |
| Transformer | HKUST | 37 | 0.074 | −0.060 | 1.00 | <0.001 |
| Transformer | Ausgrid | 299 | 0.167 | −0.070 | 1.00 | <0.001 |
| Transformer | PVDAQ | 8 | 0.109 | −0.051 | 1.00 | 0.031 |
| Gradient boosting | HKUST | 37 | 0.069 | 0.010 | 1.00 | <0.001 |
| Gradient boosting | Ausgrid | 299 | 0.182 | 0.069 | 1.00 | <0.001 |
| Gradient boosting | PVDAQ | 8 | 0.139 | 0.042 | 1.00 | 0.031 |

**Table S2. Tests of differences between models after transfer, one step ahead. A positive difference favors the first model.**

| Models | Test archive | Sites | Difference in skill score | Rank-biserial correlation | Corrected p |
|---|---|---|---|---|---|
| MLP vs LSTM | HKUST | 37 | 0.008 | 0.88 | <0.001 |
| MLP vs Transformer | HKUST | 37 | 0.062 | 1.00 | <0.001 |
| MLP vs Gradient boosting | HKUST | 37 | −0.009 | −0.82 | <0.001 |
| LSTM vs Transformer | HKUST | 37 | 0.054 | 1.00 | <0.001 |
| LSTM vs Gradient boosting | HKUST | 37 | −0.016 | −1.00 | <0.001 |
| Transformer vs Gradient boosting | HKUST | 37 | −0.070 | −1.00 | <0.001 |
| MLP vs LSTM | Ausgrid | 299 | 0.040 | 0.99 | <0.001 |
| MLP vs Transformer | Ausgrid | 299 | 0.133 | 1.00 | <0.001 |
| MLP vs Gradient boosting | Ausgrid | 299 | −0.005 | −0.37 | <0.001 |
| LSTM vs Transformer | Ausgrid | 299 | 0.093 | 1.00 | <0.001 |
| LSTM vs Gradient boosting | Ausgrid | 299 | −0.046 | −1.00 | <0.001 |
| Transformer vs Gradient boosting | Ausgrid | 299 | −0.138 | −1.00 | <0.001 |
| MLP vs LSTM | PVDAQ | 8 | 0.027 | 0.89 | 0.047 |
| MLP vs Transformer | PVDAQ | 8 | 0.070 | 1.00 | 0.047 |
| MLP vs Gradient boosting | PVDAQ | 8 | −0.023 | −1.00 | 0.047 |
| LSTM vs Transformer | PVDAQ | 8 | 0.043 | 1.00 | 0.047 |
| LSTM vs Gradient boosting | PVDAQ | 8 | −0.049 | −1.00 | 0.047 |
| Transformer vs Gradient boosting | PVDAQ | 8 | −0.093 | −1.00 | 0.047 |

**Table S3. Tests of whether one-step skill scores relative to persistence differ from zero.**

| Model | Training data | Test archive | Sites | Mean skill score | Rank-biserial correlation | Corrected p |
|---|---|---|---|---|---|---|
| MLP | Same archive | HKUST | 37 | 0.064 | 1.00 | <0.001 |
| MLP | Other archives | HKUST | 37 | 0.002 | 0.23 | 0.946 |
| MLP | Same archive | Ausgrid | 299 | 0.145 | 0.98 | <0.001 |
| MLP | Other archives | Ausgrid | 299 | 0.063 | 0.98 | <0.001 |
| MLP | Same archive | PVDAQ | 8 | 0.116 | 1.00 | 0.086 |
| MLP | Other archives | PVDAQ | 8 | 0.019 | 0.50 | 0.946 |
| LSTM | Same archive | HKUST | 37 | 0.067 | 1.00 | <0.001 |
| LSTM | Other archives | HKUST | 37 | −0.006 | −0.02 | 1.000 |
| LSTM | Same archive | Ausgrid | 299 | 0.167 | 0.99 | <0.001 |
| LSTM | Other archives | Ausgrid | 299 | 0.023 | 0.66 | <0.001 |
| LSTM | Same archive | PVDAQ | 8 | 0.115 | 1.00 | 0.086 |
| LSTM | Other archives | PVDAQ | 8 | −0.008 | 0.06 | 1.000 |
| Transformer | Same archive | HKUST | 37 | 0.074 | 1.00 | <0.001 |
| Transformer | Other archives | HKUST | 37 | −0.060 | −0.93 | <0.001 |
| Transformer | Same archive | Ausgrid | 299 | 0.167 | 0.99 | <0.001 |
| Transformer | Other archives | Ausgrid | 299 | −0.070 | −1.00 | <0.001 |
| Transformer | Same archive | PVDAQ | 8 | 0.109 | 1.00 | 0.086 |
| Transformer | Other archives | PVDAQ | 8 | −0.051 | −0.67 | 0.547 |
| Gradient boosting | Same archive | HKUST | 37 | 0.069 | 1.00 | <0.001 |
| Gradient boosting | Other archives | HKUST | 37 | 0.010 | 0.39 | 0.235 |
| Gradient boosting | Same archive | Ausgrid | 299 | 0.182 | 1.00 | <0.001 |
| Gradient boosting | Other archives | Ausgrid | 299 | 0.069 | 0.99 | <0.001 |
| Gradient boosting | Same archive | PVDAQ | 8 | 0.139 | 1.00 | 0.086 |
| Gradient boosting | Other archives | PVDAQ | 8 | 0.042 | 1.00 | 0.086 |

**Table S4. Pooled skill scores and gaps for all models, horizons and references. Brackets give 95% intervals where they were calculated. The last two columns give the number of transfers with positive skill and the number of seeds.**

| Condition | Reference | Model | Training archive | Other archives | Gap | Gap, equal archive weight | Gap, daylight records | Positive transfers of 12 | Seeds |
|---|---|---|---|---|---|---|---|---|---|
| One step | Persistence | MLP | 0.136 | 0.056 | 0.081 [0.053, 0.106] | 0.089 | 0.080 | 9 | 5 |
| One step | Persistence | LSTM | 0.155 | 0.019 | 0.135 [0.107, 0.165] | 0.115 | 0.132 | 7 | 5 |
| One step | Persistence | Transformer | 0.156 | −0.068 | 0.224 [0.190, 0.260] | 0.188 | 0.216 | 5 | 5 |
| One step | Persistence | Gradient boosting | 0.169 | 0.062 | 0.107 [0.088, 0.128] | 0.093 | 0.105 | 9 | 5 |
| One step | Clear-sky persistence | MLP | −0.014 | −0.110 | 0.096 [0.061, 0.129] | 0.100 | 0.095 | 3 | 5 |
| One step | Clear-sky persistence | LSTM | 0.008 | −0.153 | 0.161 [0.124, 0.201] | 0.129 | 0.157 | 2 | 5 |
| One step | Clear-sky persistence | Transformer | 0.009 | −0.257 | 0.266 [0.222, 0.317] | 0.212 | 0.256 | 2 | 5 |
| One step | Clear-sky persistence | Gradient boosting | 0.024 | −0.103 | 0.127 [0.102, 0.156] | 0.104 | 0.125 | 5 | 5 |
| One step | Combined reference | MLP | −0.032 | −0.131 | 0.099 | 0.101 | 0.099 | 3 | 5 |
| One step | Combined reference | LSTM | −0.010 | −0.176 | 0.165 | 0.130 | 0.161 | 2 | 5 |
| One step | Combined reference | Transformer | −0.009 | −0.281 | 0.272 | 0.215 | 0.262 | 1 | 5 |
| One step | Combined reference | Gradient boosting | 0.005 | −0.125 | 0.130 | 0.105 | 0.128 | 4 | 5 |
| 30 min | Persistence | MLP | 0.144 | 0.058 | 0.086 | 0.077 | 0.084 | 12 | 3 |
| 30 min | Persistence | LSTM | 0.165 | 0.016 | 0.149 | 0.097 | 0.141 | 11 | 3 |
| 30 min | Persistence | Transformer | 0.168 | −0.031 | 0.199 | 0.124 | 0.188 | 10 | 3 |
| 30 min | Persistence | Gradient boosting | 0.179 | 0.072 | 0.106 | 0.077 | 0.104 | 12 | 3 |
| 30 min | Clear-sky persistence | MLP | −0.014 | −0.117 | 0.103 | 0.094 | 0.101 | 2 | 3 |
| 30 min | Clear-sky persistence | LSTM | 0.010 | −0.168 | 0.179 | 0.118 | 0.169 | 4 | 3 |
| 30 min | Clear-sky persistence | Transformer | 0.014 | −0.224 | 0.238 | 0.152 | 0.225 | 2 | 3 |
| 30 min | Clear-sky persistence | Gradient boosting | 0.027 | −0.101 | 0.128 | 0.094 | 0.124 | 5 | 3 |
| 30 min | Combined reference | MLP | −0.034 | −0.139 | 0.105 | 0.096 | 0.103 | 2 | 3 |
| 30 min | Combined reference | LSTM | −0.010 | −0.193 | 0.183 | 0.121 | 0.173 | 2 | 3 |
| 30 min | Combined reference | Transformer | −0.007 | −0.250 | 0.243 | 0.155 | 0.229 | 2 | 3 |
| 30 min | Combined reference | Gradient boosting | 0.005 | −0.125 | 0.130 | 0.096 | 0.127 | 2 | 3 |
| 60 min | Persistence | MLP | 0.262 | 0.169 | 0.092 | 0.103 | 0.088 | 12 | 3 |
| 60 min | Persistence | LSTM | 0.280 | 0.138 | 0.142 | 0.132 | 0.130 | 12 | 3 |
| 60 min | Persistence | Transformer | 0.286 | 0.118 | 0.168 | 0.147 | 0.155 | 12 | 3 |
| 60 min | Persistence | Gradient boosting | 0.293 | 0.183 | 0.110 | 0.103 | 0.104 | 12 | 3 |
| 60 min | Clear-sky persistence | MLP | 0.009 | −0.116 | 0.125 | 0.149 | 0.118 | 2 | 3 |
| 60 min | Clear-sky persistence | LSTM | 0.033 | −0.159 | 0.192 | 0.192 | 0.175 | 2 | 3 |
| 60 min | Clear-sky persistence | Transformer | 0.042 | −0.186 | 0.228 | 0.216 | 0.208 | 2 | 3 |
| 60 min | Clear-sky persistence | Gradient boosting | 0.050 | −0.099 | 0.148 | 0.150 | 0.139 | 2 | 3 |
| 60 min | Combined reference | MLP | −0.045 | −0.177 | 0.132 | 0.159 | 0.124 | 1 | 3 |
| 60 min | Combined reference | LSTM | −0.023 | −0.227 | 0.204 | 0.204 | 0.186 | 2 | 3 |
| 60 min | Combined reference | Transformer | −0.013 | −0.257 | 0.244 | 0.231 | 0.223 | 2 | 3 |
| 60 min | Combined reference | Gradient boosting | −0.006 | −0.161 | 0.155 | 0.159 | 0.145 | 1 | 3 |
| 180 min | Persistence | MLP | 0.481 | 0.387 | 0.094 [0.068, 0.126] | 0.115 | 0.096 | 12 | 3 |
| 180 min | Persistence | LSTM | 0.507 | 0.374 | 0.133 [0.088, 0.167] | 0.148 | 0.130 | 12 | 3 |
| 180 min | Persistence | Transformer | 0.507 | 0.366 | 0.140 [0.060, 0.170] | 0.147 | 0.137 | 12 | 3 |
| 180 min | Persistence | Gradient boosting | 0.506 | 0.391 | 0.114 [0.096, 0.139] | 0.127 | 0.115 | 12 | 3 |
| 180 min | Clear-sky persistence | MLP | 0.196 | 0.049 | 0.147 [0.107, 0.194] | 0.185 | 0.138 | 10 | 3 |
| 180 min | Clear-sky persistence | LSTM | 0.235 | 0.032 | 0.203 [0.141, 0.254] | 0.238 | 0.185 | 9 | 3 |
| 180 min | Clear-sky persistence | Transformer | 0.234 | 0.019 | 0.215 [0.128, 0.260] | 0.237 | 0.195 | 9 | 3 |
| 180 min | Clear-sky persistence | Gradient boosting | 0.233 | 0.055 | 0.177 [0.150, 0.213] | 0.206 | 0.165 | 10 | 3 |
| 180 min | Combined reference | MLP | −0.091 | −0.293 | 0.202 | 0.273 | 0.189 | 0 | 3 |
| 180 min | Combined reference | LSTM | −0.039 | −0.329 | 0.290 | 0.359 | 0.265 | 1 | 3 |
| 180 min | Combined reference | Transformer | −0.039 | −0.349 | 0.311 | 0.362 | 0.283 | 1 | 3 |
| 180 min | Combined reference | Gradient boosting | −0.045 | −0.291 | 0.246 | 0.309 | 0.229 | 1 | 3 |
| One step, all archives at 30 min | Persistence | MLP | 0.149 | 0.112 | 0.037 [0.013, 0.059] | 0.064 | 0.037 | 12 | 5 |
| One step, all archives at 30 min | Persistence | LSTM | 0.167 | 0.103 | 0.065 [0.049, 0.083] | 0.076 | 0.060 | 12 | 5 |
| One step, all archives at 30 min | Persistence | Transformer | 0.168 | 0.096 | 0.073 [0.058, 0.093] | 0.088 | 0.067 | 12 | 5 |
| One step, all archives at 30 min | Persistence | Gradient boosting | 0.181 | 0.125 | 0.056 [0.046, 0.070] | 0.069 | 0.055 | 12 | 5 |
| One step, all archives at 30 min | Clear-sky persistence | MLP | −0.014 | −0.058 | 0.044 [0.016, 0.072] | 0.083 | 0.044 | 2 | 5 |
| One step, all archives at 30 min | Clear-sky persistence | LSTM | 0.008 | −0.069 | 0.077 [0.058, 0.101] | 0.096 | 0.072 | 2 | 5 |
| One step, all archives at 30 min | Clear-sky persistence | Transformer | 0.009 | −0.078 | 0.087 [0.069, 0.112] | 0.111 | 0.080 | 2 | 5 |
| One step, all archives at 30 min | Clear-sky persistence | Gradient boosting | 0.024 | −0.044 | 0.067 [0.055, 0.085] | 0.088 | 0.066 | 2 | 5 |
| One step, all archives at 30 min | Combined reference | MLP | −0.032 | −0.078 | 0.046 | 0.084 | 0.046 | 2 | 5 |
| One step, all archives at 30 min | Combined reference | LSTM | −0.011 | −0.090 | 0.079 | 0.097 | 0.074 | 2 | 5 |
| One step, all archives at 30 min | Combined reference | Transformer | −0.010 | −0.098 | 0.088 | 0.113 | 0.081 | 1 | 5 |
| One step, all archives at 30 min | Combined reference | Gradient boosting | 0.004 | −0.065 | 0.069 | 0.090 | 0.067 | 2 | 5 |
| 180 min, all archives at 30 min | Persistence | MLP | 0.481 | 0.388 | 0.092 [0.067, 0.123] | 0.114 | 0.095 | 12 | 3 |
| 180 min, all archives at 30 min | Persistence | LSTM | 0.508 | 0.381 | 0.128 [0.096, 0.155] | 0.144 | 0.130 | 12 | 3 |
| 180 min, all archives at 30 min | Persistence | Transformer | 0.508 | 0.397 | 0.111 [0.086, 0.137] | 0.125 | 0.112 | 12 | 3 |
| 180 min, all archives at 30 min | Persistence | Gradient boosting | 0.507 | 0.394 | 0.113 [0.091, 0.135] | 0.127 | 0.114 | 12 | 3 |
| 180 min, all archives at 30 min | Clear-sky persistence | MLP | 0.193 | 0.048 | 0.144 [0.105, 0.188] | 0.188 | 0.137 | 9 | 3 |
| 180 min, all archives at 30 min | Clear-sky persistence | LSTM | 0.235 | 0.036 | 0.199 [0.159, 0.238] | 0.237 | 0.187 | 8 | 3 |
| 180 min, all archives at 30 min | Clear-sky persistence | Transformer | 0.235 | 0.061 | 0.174 [0.137, 0.212] | 0.208 | 0.161 | 9 | 3 |
| 180 min, all archives at 30 min | Clear-sky persistence | Gradient boosting | 0.232 | 0.057 | 0.176 [0.146, 0.208] | 0.212 | 0.164 | 11 | 3 |
| 180 min, all archives at 30 min | Combined reference | MLP | −0.095 | −0.294 | 0.198 | 0.277 | 0.188 | 0 | 3 |
| 180 min, all archives at 30 min | Combined reference | LSTM | −0.039 | −0.317 | 0.278 | 0.353 | 0.261 | 1 | 3 |
| 180 min, all archives at 30 min | Combined reference | Transformer | −0.038 | −0.281 | 0.243 | 0.308 | 0.225 | 1 | 3 |
| 180 min, all archives at 30 min | Combined reference | Gradient boosting | −0.046 | −0.291 | 0.245 | 0.317 | 0.229 | 1 | 3 |
| One step, 30 min data, site profile | Persistence | MLP | 0.178 | 0.145 | 0.032 | 0.017 | 0.031 | 12 | 3 |
| One step, 30 min data, site profile | Persistence | LSTM | 0.189 | 0.182 | 0.007 | 0.009 | 0.007 | 12 | 3 |
| One step, 30 min data, site profile | Persistence | Transformer | 0.191 | 0.184 | 0.007 | 0.009 | 0.007 | 12 | 3 |
| One step, 30 min data, site profile | Persistence | Gradient boosting | 0.203 | 0.180 | 0.023 | 0.028 | 0.023 | 12 | 3 |
| One step, 30 min data, site profile | Clear-sky persistence | MLP | 0.022 | −0.016 | 0.039 | 0.022 | 0.037 | 4 | 3 |
| One step, 30 min data, site profile | Clear-sky persistence | LSTM | 0.036 | 0.027 | 0.009 | 0.013 | 0.009 | 11 | 3 |
| One step, 30 min data, site profile | Clear-sky persistence | Transformer | 0.038 | 0.029 | 0.009 | 0.014 | 0.008 | 9 | 3 |
| One step, 30 min data, site profile | Clear-sky persistence | Gradient boosting | 0.052 | 0.024 | 0.028 | 0.035 | 0.028 | 9 | 3 |
| One step, 30 min data, site profile | Combined reference | MLP | 0.005 | −0.034 | 0.039 | 0.022 | 0.037 | 2 | 3 |
| One step, 30 min data, site profile | Combined reference | LSTM | 0.018 | 0.009 | 0.009 | 0.014 | 0.010 | 9 | 3 |
| One step, 30 min data, site profile | Combined reference | Transformer | 0.020 | 0.011 | 0.009 | 0.015 | 0.009 | 7 | 3 |
| One step, 30 min data, site profile | Combined reference | Gradient boosting | 0.033 | 0.004 | 0.028 | 0.035 | 0.028 | 7 | 3 |
| 180 min, 30 min data, site profile | Persistence | MLP | 0.541 | 0.519 | 0.022 | 0.017 | 0.022 | 12 | 3 |
| 180 min, 30 min data, site profile | Persistence | LSTM | 0.545 | 0.530 | 0.015 | 0.024 | 0.016 | 12 | 3 |
| 180 min, 30 min data, site profile | Persistence | Transformer | 0.545 | 0.523 | 0.022 | 0.031 | 0.023 | 12 | 3 |
| 180 min, 30 min data, site profile | Persistence | Gradient boosting | 0.558 | 0.522 | 0.036 | 0.034 | 0.039 | 12 | 3 |
| 180 min, 30 min data, site profile | Clear-sky persistence | MLP | 0.288 | 0.255 | 0.033 | 0.028 | 0.032 | 12 | 3 |
| 180 min, 30 min data, site profile | Clear-sky persistence | LSTM | 0.294 | 0.271 | 0.024 | 0.038 | 0.023 | 12 | 3 |
| 180 min, 30 min data, site profile | Clear-sky persistence | Transformer | 0.294 | 0.261 | 0.034 | 0.051 | 0.033 | 12 | 3 |
| 180 min, 30 min data, site profile | Clear-sky persistence | Gradient boosting | 0.314 | 0.259 | 0.055 | 0.055 | 0.055 | 12 | 3 |
| 180 min, 30 min data, site profile | Combined reference | MLP | 0.038 | −0.006 | 0.044 | 0.039 | 0.042 | 6 | 3 |
| 180 min, 30 min data, site profile | Combined reference | LSTM | 0.045 | 0.013 | 0.032 | 0.055 | 0.031 | 6 | 3 |
| 180 min, 30 min data, site profile | Combined reference | Transformer | 0.044 | −0.004 | 0.047 | 0.076 | 0.047 | 5 | 3 |
| 180 min, 30 min data, site profile | Combined reference | Gradient boosting | 0.068 | −0.005 | 0.073 | 0.078 | 0.073 | 6 | 3 |

**Table S5. Skill scores one step ahead when each model is trained on three archives and tested on the fourth (mean ± standard deviation over three seeds). The last column is the share of the transfer gap that is recovered.**

| Interval | Reference | Model | DKASC | HKUST | Ausgrid | PVDAQ | Pooled | Gap recovered |
|---|---|---|---|---|---|---|---|---|
| Native | Persistence | MLP | 0.115 ± 0.003 | 0.056 ± 0.012 | 0.061 ± 0.007 | 0.054 ± 0.028 | 0.060 | 6% |
| Native | Persistence | LSTM | 0.123 ± 0.016 | 0.033 ± 0.055 | 0.062 ± 0.006 | 0.072 ± 0.032 | 0.059 | 29% |
| Native | Persistence | Transformer | 0.126 ± 0.028 | 0.049 ± 0.048 | 0.046 ± 0.015 | 0.078 ± 0.007 | 0.047 | 52% |
| Native | Persistence | Gradient boosting | 0.138 ± 0.002 | 0.058 ± 0.001 | 0.085 ± 0.005 | 0.091 ± 0.004 | 0.083 | 19% |
| Native | Clear-sky persistence | MLP | −0.011 ± 0.003 | 0.016 ± 0.012 | −0.124 ± 0.008 | −0.001 ± 0.030 | −0.106 | 5% |
| Native | Clear-sky persistence | LSTM | −0.002 ± 0.019 | −0.008 ± 0.057 | −0.123 ± 0.007 | 0.019 ± 0.034 | −0.107 | 29% |
| Native | Clear-sky persistence | Transformer | 0.001 ± 0.032 | 0.009 ± 0.050 | −0.142 ± 0.018 | 0.025 ± 0.007 | −0.121 | 51% |
| Native | Clear-sky persistence | Gradient boosting | 0.015 ± 0.002 | 0.018 ± 0.001 | −0.095 ± 0.006 | 0.038 ± 0.004 | −0.079 | 19% |
| 30 min | Persistence | MLP | 0.270 ± 0.037 | 0.143 ± 0.027 | 0.113 ± 0.021 | 0.179 ± 0.016 | 0.118 | 16% |
| 30 min | Persistence | LSTM | 0.284 ± 0.012 | 0.151 ± 0.012 | 0.121 ± 0.014 | 0.174 ± 0.010 | 0.126 | 36% |
| 30 min | Persistence | Transformer | 0.297 ± 0.012 | 0.146 ± 0.027 | 0.126 ± 0.011 | 0.156 ± 0.026 | 0.130 | 47% |
| 30 min | Persistence | Gradient boosting | 0.307 ± 0.000 | 0.164 ± 0.002 | 0.142 ± 0.000 | 0.187 ± 0.003 | 0.146 | 37% |
| 30 min | Clear-sky persistence | MLP | −0.047 ± 0.053 | 0.011 ± 0.032 | −0.060 ± 0.025 | 0.019 ± 0.019 | −0.051 | 16% |
| 30 min | Clear-sky persistence | LSTM | −0.028 ± 0.018 | 0.020 ± 0.013 | −0.051 ± 0.017 | 0.013 ± 0.012 | −0.042 | 36% |
| 30 min | Clear-sky persistence | Transformer | −0.008 ± 0.017 | 0.014 ± 0.032 | −0.045 ± 0.013 | −0.009 ± 0.032 | −0.038 | 47% |
| 30 min | Clear-sky persistence | Gradient boosting | 0.005 ± 0.001 | 0.034 ± 0.002 | −0.027 ± 0.001 | 0.029 ± 0.004 | −0.019 | 37% |

**Table S6. Skill scores one step ahead, relative to persistence, for each combination of training and test interval at the same sites.**

| Model | Training interval | Test interval | DKASC | HKUST | PVDAQ | Mean |
|---|---|---|---|---|---|---|
| MLP | 15 min | 15 min | 0.161 | 0.064 | 0.114 | 0.113 |
| MLP | 15 min | 30 min | 0.185 | 0.107 | 0.124 | 0.139 |
| MLP | 30 min | 15 min | −0.024 | 0.015 | 0.042 | 0.011 |
| MLP | 30 min | 30 min | 0.344 | 0.158 | 0.214 | 0.239 |
| LSTM | 15 min | 15 min | 0.154 | 0.065 | 0.113 | 0.110 |
| LSTM | 15 min | 30 min | 0.049 | 0.062 | 0.096 | 0.069 |
| LSTM | 30 min | 15 min | −0.291 | −0.059 | −0.026 | −0.125 |
| LSTM | 30 min | 30 min | 0.352 | 0.170 | 0.215 | 0.246 |
| Transformer | 15 min | 15 min | 0.180 | 0.078 | 0.107 | 0.122 |
| Transformer | 15 min | 30 min | −0.085 | −0.103 | 0.015 | −0.058 |
| Transformer | 30 min | 15 min | −0.794 | −0.442 | −0.257 | −0.498 |
| Transformer | 30 min | 30 min | 0.347 | 0.161 | 0.207 | 0.238 |
| Gradient boosting | 15 min | 15 min | 0.185 | 0.066 | 0.138 | 0.130 |
| Gradient boosting | 15 min | 30 min | 0.222 | 0.103 | 0.132 | 0.152 |
| Gradient boosting | 30 min | 15 min | 0.012 | −0.023 | 0.058 | 0.016 |
| Gradient boosting | 30 min | 30 min | 0.365 | 0.158 | 0.229 | 0.251 |

**Table S7. Transfer gap relative to persistence after removing one archive (Control H) and with untuned network settings (Control G).**

| Condition | Archives | MLP | LSTM | Transformer | Gradient boosting |
|---|---|---|---|---|---|
| One step | All archives | 0.081 | 0.135 | 0.224 | 0.107 |
| One step | Without DKASC | 0.084 | 0.112 | 0.212 | 0.111 |
| One step | Without HKUST | 0.082 | 0.159 | 0.226 | 0.111 |
| One step | Without Ausgrid | 0.030 | 0.038 | 0.059 | 0.023 |
| One step | Without PVDAQ | 0.082 | 0.150 | 0.256 | 0.111 |
| One step, all archives at 30 min | All archives | 0.037 | 0.065 | 0.073 | 0.056 |
| One step, all archives at 30 min | Without DKASC | 0.034 | 0.061 | 0.066 | 0.053 |
| One step, all archives at 30 min | Without HKUST | 0.037 | 0.067 | 0.079 | 0.058 |
| One step, all archives at 30 min | Without Ausgrid | 0.046 | 0.059 | 0.066 | 0.039 |
| One step, all archives at 30 min | Without PVDAQ | 0.037 | 0.067 | 0.075 | 0.061 |
| 180 min | All archives | 0.094 | 0.133 | 0.140 | 0.114 |
| 180 min | Without DKASC | 0.077 | 0.114 | 0.138 | 0.112 |
| 180 min | Without HKUST | 0.111 | 0.143 | 0.143 | 0.118 |
| 180 min | Without Ausgrid | 0.130 | 0.117 | 0.099 | 0.090 |
| 180 min | Without PVDAQ | 0.092 | 0.145 | 0.146 | 0.116 |
| One step, untuned settings | All archives | 0.106 | 0.169 | 0.549 | not applicable |

**Table S8. Further controls with gradient boosting one step ahead, relative to persistence. The capacity check uses only training data to calculate $c_i$. The baselines differ slightly from Table 4 because their training examples were drawn separately and three seeds were used, not five.**

| Interval | Condition | Same archive or group | Transferred | Gap |
|---|---|---|---|---|
| Native | Baseline | 0.167 | 0.059 | 0.108 |
| Native | Baseline for B, 37 Ausgrid homes scored | 0.124 | 0.039 | 0.085 |
| Native | B. Trained on 37 Ausgrid homes | 0.124 | 0.036 | 0.088 |
| Native | Capacity check | 0.161 | 0.055 | 0.106 |
| Native | D. Halves of the same archive | 0.166 | 0.164 | 0.001 |
| Native | D. Single PVDAQ systems | 0.151 | 0.081 | 0.070 |
| Native | E. Small and large PVDAQ systems | 0.140 | 0.123 | 0.017 |
| 30 min | Baseline | 0.181 | 0.122 | 0.058 |
| 30 min | Baseline for B, 37 Ausgrid homes scored | 0.182 | 0.128 | 0.054 |
| 30 min | B. Trained on 37 Ausgrid homes | 0.182 | 0.126 | 0.056 |
| 30 min | Capacity check | 0.176 | 0.118 | 0.057 |
| 30 min | D. Halves of the same archive | 0.179 | 0.177 | 0.002 |
| 30 min | D. Single PVDAQ systems | 0.227 | 0.163 | 0.064 |
| 30 min | E. Small and large PVDAQ systems | 0.229 | 0.213 | 0.016 |
| Native | F. Three archives, without irradiance | 0.080 | 0.058 | 0.022 |
| Native | F. Three archives, with irradiance | 0.040 | −0.433 | 0.474 |

**Table S9. PVDAQ systems.**

| System | Location | Köppen zone | Rated capacity (kW) | Period | Test period | Valid test records |
|---|---|---|---|---|---|---|
| 4 | Golden, Colorado | BSk | 1.0 | Aug 2007 to Feb 2023 | Nov 2020 to Feb 2023 | 61,135 |
| 1283 | Golden, Colorado | BSk | 408.2 | Jan 2012 to Nov 2020 | Jul 2019 to Nov 2020 | 30,068 |
| 34 | Las Vegas, Nevada | BWh | 146.6 | Aug 2010 to Jul 2020 | Jan 2019 to Jul 2020 | 48,432 |
| 1367 | Henderson, Nevada | BWh | 277.2 | May 2013 to May 2020 | Apr to May 2020 | 1,193 |
| 1199 | Baltimore County, Maryland | Cfa | 52.9 | May 2010 to Jan 2020 | Aug 2018 to Jan 2020 | 25,197 |
| 4901 | Gaithersburg, Maryland | Cfa | 242.5 | Jul 2014 to Mar 2018 | Aug 2017 to Mar 2018 | 18,510 |
| 1239 | Presque Isle, Maine | Dfb | 20.2 | Sep 2011 to Mar 2020 | Dec 2018 to Mar 2020 | 24,401 |
| 1422 | Vermont | Dfb | 6.0 | Nov 2014 to Jan 2018 | Aug 2017 to Jan 2018 | 14,392 |

**Table S10. Normalized RMSE in percent of site capacity by training archive (means of the four models).**

| Horizon | Records | Test archive | Persistence | Clear-sky persistence | Combined reference | Trained on DKASC | Trained on HKUST | Trained on Ausgrid | Trained on PVDAQ |
|---|---|---|---|---|---|---|---|---|---|
| One step | All | DKASC | 5.6 | 4.9 | 4.8 | 4.6 | 4.9 | 6.3 | 5.0 |
| One step | All | HKUST | 5.8 | 5.5 | 5.6 | 5.7 | 5.4 | 6.2 | 5.4 |
| One step | All | Ausgrid | 8.4 | 7.0 | 6.9 | 8.3 | 8.3 | 7.0 | 8.1 |
| One step | All | PVDAQ | 7.4 | 7.1 | 7.0 | 7.0 | 6.7 | 8.6 | 6.6 |
| One step | Daylight | DKASC | 8.4 | 7.4 | 7.2 | 7.0 | 7.4 | 9.4 | 7.4 |
| One step | Daylight | HKUST | 8.6 | 8.3 | 8.4 | 8.6 | 8.0 | 9.3 | 8.0 |
| One step | Daylight | Ausgrid | 12.6 | 10.6 | 10.3 | 12.5 | 12.3 | 10.5 | 12.0 |
| One step | Daylight | PVDAQ | 10.0 | 9.5 | 9.4 | 9.3 | 9.1 | 11.3 | 8.8 |
| 180 min | All | DKASC | 30.2 | 17.8 | 9.8 | 9.0 | 13.5 | 15.3 | 14.4 |
| 180 min | All | HKUST | 22.9 | 15.5 | 12.3 | 15.3 | 11.0 | 13.9 | 11.7 |
| 180 min | All | Ausgrid | 26.8 | 17.3 | 12.4 | 16.6 | 16.2 | 13.2 | 16.5 |
| 180 min | All | PVDAQ | 29.1 | 17.9 | 14.4 | 15.9 | 14.0 | 19.6 | 13.1 |
| 180 min | Daylight | DKASC | 40.5 | 26.2 | 14.5 | 13.3 | 19.8 | 22.4 | 20.4 |
| 180 min | Daylight | HKUST | 31.9 | 22.9 | 18.2 | 22.8 | 16.4 | 20.5 | 17.4 |
| 180 min | Daylight | Ausgrid | 37.0 | 26.1 | 18.7 | 24.7 | 23.9 | 19.8 | 24.1 |
| 180 min | Daylight | PVDAQ | 34.5 | 23.5 | 18.5 | 21.3 | 18.7 | 25.3 | 17.4 |

**Table S11. Increase in RMSE at PVDAQ systems, in percent of the RMSE of models trained on PVDAQ, by Köppen zone (two systems per zone, 30 min data, means of the four models).**

| Horizon | Trained on | BSk | BWh | Cfa | Dfb |
|---|---|---|---|---|---|
| One step | DKASC | 14% | 14% | 17% | 14% |
| One step | HKUST | 4% | 11% | 4% | 3% |
| One step | Ausgrid | 7% | 37% | 18% | 12% |
| 180 min | DKASC | 38% | 4% | 44% | 42% |
| 180 min | HKUST | 14% | 11% | 12% | 2% |
| 180 min | Ausgrid | 26% | 93% | 54% | 28% |

**Table S12. Mean bias of daylight forecasts 180 min ahead, in percent of site capacity (means of the four models). Positive values are forecasts that are too high.**

| Trained on | Tested on DKASC | Tested on HKUST | Tested on Ausgrid | Tested on PVDAQ |
|---|---|---|---|---|
| DKASC | 1.9 | 12.3 | 8.3 | 5.9 |
| HKUST | −10.1 | 1.6 | −2.7 | −3.2 |
| Ausgrid | −10.5 | 5.3 | −0.6 | −6.3 |
| PVDAQ | −8.3 | 1.2 | −0.2 | −2.6 |

**Table S13. Ratio of the nRMSE in variable daylight periods to the nRMSE of all daylight records (medians over sites with at least 20 variable records; model values also over models and seeds). The last column is the share of daylight records in variable periods.**

| Horizon | Test archive | Sites | Persistence | Clear-sky persistence | Trained on same archive | Trained on another archive | Variable records |
|---|---|---|---|---|---|---|---|
| One step | DKASC | 1 | 2.04 | 2.30 | 2.17 | 2.09 | 8% |
| One step | HKUST | 37 | 1.87 | 1.93 | 1.91 | 1.82 | 10% |
| One step | Ausgrid | 298 | 1.22 | 1.31 | 1.31 | 1.26 | 24% |
| One step | PVDAQ | 8 | 2.03 | 2.08 | 1.99 | 1.91 | 13% |
| 180 min | DKASC | 1 | 0.99 | 0.78 | 1.30 | 1.03 | 6% |
| 180 min | HKUST | 37 | 1.13 | 1.09 | 1.14 | 1.06 | 9% |
| 180 min | Ausgrid | 298 | 0.93 | 0.77 | 1.00 | 1.02 | 17% |
| 180 min | PVDAQ | 8 | 1.10 | 1.01 | 1.20 | 1.11 | 11% |
