# Tables

**Table 1. Source archives. Scored sites have at least two valid test records and some output in the test period. Periods are those of the scored sites.**

| Archive | Location | Köppen zone | Sites available | Sites scored | Published interval | Period | Test period |
|---|---|---|---|---|---|---|---|
| DKASC | Alice Springs, Australia | BWh | 1 | 1 | 5 min | Jan 2009 to Sep 2025 | Mar 2023 to Sep 2025 |
| HKUST | Hong Kong | Cwa | 60 | 37 | 15 or 60 min (power), 1 min (weather) | Jun 2021 to Dec 2023 | Jul to Dec 2023 |
| Ausgrid | Sydney region, Australia | Cfa | 300 | 299 | 30 min | Jul 2010 to Jun 2013 | Jan to Jun 2013 |
| PVDAQ | United States | BSk, BWh, Cfa, Dfb | 8 | 8 | 1 min or longer | Aug 2007 to Feb 2023 | Different for each system (Table S9) |

**Table 2. Model settings. The values selected for the neural networks were fixed for all later experiments.**

| Model | Search space (12 random configurations each) | Selected | Training |
|---|---|---|---|
| MLP | Hidden layers 8; 16-8; 32-16; 64-32; 32-16-8; 64-32-16. Regularization 0, 0.01, 0.05, 0.1 | One hidden layer of 8 units, regularization 0 | Scaled conjugate gradient, 15% of training data held out for early stopping |
| LSTM | Units 16, 32, 64, 128. Learning rate 0.01, 0.003, 0.001, 0.0003. Epochs 10, 20, 30 | 128 units, learning rate 0.003, 10 epochs | Adam, batch size 256 |
| Transformer | Embedding size 16, 32, 64. Heads 2, 4, 8. Learning rate 0.001, 0.0003, 0.0001. Epochs 15, 30, 45 | Embedding size 16, 2 heads, learning rate 0.001, 45 epochs | Adam, batch size 256 |
| Gradient boosting | None | Learning rate 0.06, up to 400 iterations | 15% of training data held out, stop after 25 iterations without improvement |

**Table 3. Controls on the transfer gap.**

| Control | Possible cause | Change made | Models |
|---|---|---|---|
| A | Sampling interval | DKASC, HKUST and PVDAQ averaged to 30 min, as in Ausgrid; also training at one interval and testing at the other at the same sites | All four |
| B | Number of sites | Ausgrid reduced to 37 randomly chosen homes, as in HKUST | Gradient boosting |
| C | Reference forecast | Persistence replaced by clear-sky persistence and by a combined reference | All four |
| D | Any unseen site | Transfer between random halves of one archive, and between single PVDAQ systems | Gradient boosting |
| E | Installation size | Transfer between small and large PVDAQ systems, split at the median capacity of 82 kW | Gradient boosting |
| F | Limited inputs | Measured irradiance at the target step added, in the three archives that have it | Gradient boosting |
| G | Tuning on one archive | Neural networks repeated with untuned settings, and results recalculated without HKUST | All four (untuned settings: neural networks) |
| H | One dominant archive | Results recalculated without each archive in turn | All four |
| I | Opposite seasons | Day of year shifted by half a year for transfers between hemispheres | All four |
| J | Sun position and site geometry | Time inputs replaced by the clear-sky profile of each site | All four |

**Table 4. Pooled skill scores in the training archive and in the other archives, relative to three references. Brackets give 95% intervals from resampling sites, weeks and seeds.**

| Horizon | Model | Persistence: training archive | Persistence: other archives | Persistence: gap | Clear-sky: training archive | Clear-sky: other archives | Clear-sky: gap | Combined: training archive | Combined: other archives |
|---|---|---|---|---|---|---|---|---|---|
| One step | MLP | 0.136 | 0.056 | 0.081 [0.053, 0.106] | −0.014 | −0.110 | 0.096 [0.061, 0.129] | −0.032 | −0.131 |
| One step | LSTM | 0.155 | 0.019 | 0.135 [0.107, 0.165] | 0.008 | −0.153 | 0.161 [0.124, 0.201] | −0.010 | −0.176 |
| One step | Transformer | 0.156 | −0.068 | 0.224 [0.190, 0.260] | 0.009 | −0.257 | 0.266 [0.222, 0.317] | −0.009 | −0.281 |
| One step | Gradient boosting | 0.169 | 0.062 | 0.107 [0.088, 0.128] | 0.024 | −0.103 | 0.127 [0.102, 0.156] | 0.005 | −0.125 |
| 180 min | MLP | 0.481 | 0.387 | 0.094 [0.068, 0.126] | 0.196 | 0.049 | 0.147 [0.107, 0.194] | −0.091 | −0.293 |
| 180 min | LSTM | 0.507 | 0.374 | 0.133 [0.088, 0.167] | 0.235 | 0.032 | 0.203 [0.141, 0.254] | −0.039 | −0.329 |
| 180 min | Transformer | 0.507 | 0.366 | 0.140 [0.060, 0.170] | 0.234 | 0.019 | 0.215 [0.128, 0.260] | −0.039 | −0.349 |
| 180 min | Gradient boosting | 0.506 | 0.391 | 0.114 [0.096, 0.139] | 0.233 | 0.055 | 0.177 [0.150, 0.213] | −0.045 | −0.291 |

**Table 5. Normalized RMSE of daylight records in percent of site capacity. Model values are means of the four models. One percent of capacity is 10 kW per MW.**

| Horizon | Test archive | Persistence | Clear-sky persistence | Combined reference | Trained on same archive | Trained on another archive |
|---|---|---|---|---|---|---|
| One step | DKASC | 8.4 | 7.4 | 7.2 | 7.0 | 8.1 |
| One step | HKUST | 8.6 | 8.3 | 8.4 | 8.0 | 8.6 |
| One step | Ausgrid | 12.6 | 10.6 | 10.3 | 10.5 | 12.3 |
| One step | PVDAQ | 10.0 | 9.5 | 9.4 | 8.8 | 9.9 |
| 180 min | DKASC | 40.5 | 26.2 | 14.5 | 13.3 | 20.9 |
| 180 min | HKUST | 31.9 | 22.9 | 18.2 | 16.4 | 20.3 |
| 180 min | Ausgrid | 37.0 | 26.1 | 18.7 | 19.8 | 24.2 |
| 180 min | PVDAQ | 34.5 | 23.5 | 18.5 | 17.4 | 21.8 |

**Table 6. Pooled transfer gap relative to persistence under the main controls. Values in parentheses are reductions relative to the gap at native intervals.**

| Horizon | Condition | MLP | LSTM | Transformer | Gradient boosting |
|---|---|---|---|---|---|
| One step | Native intervals | 0.081 | 0.135 | 0.224 | 0.107 |
| One step | Native intervals, seasons aligned (I) | 0.071 (12%) | 0.123 (9%) | 0.215 (4%) | 0.104 (3%) |
| One step | All archives at 30 min (A) | 0.037 (55%) | 0.065 (52%) | 0.073 (68%) | 0.056 (47%) |
| One step | 30 min, seasons aligned (A and I) | 0.018 (78%) | 0.036 (73%) | 0.048 (79%) | 0.041 (61%) |
| One step | 30 min, site profile (A and J) | 0.032 (60%) | 0.007 (95%) | 0.007 (97%) | 0.023 (78%) |
| 180 min | Native intervals | 0.094 | 0.133 | 0.140 | 0.114 |
| 180 min | Native intervals, seasons aligned (I) | 0.062 (35%) | 0.098 (26%) | 0.106 (24%) | 0.080 (30%) |
| 180 min | All archives at 30 min (A) | 0.092 (2%) | 0.128 (4%) | 0.111 (21%) | 0.113 (1%) |
| 180 min | 30 min, seasons aligned (A and I) | 0.059 (37%) | 0.094 (29%) | 0.077 (45%) | 0.077 (33%) |
| 180 min | 30 min, site profile (A and J) | 0.022 (77%) | 0.015 (89%) | 0.022 (85%) | 0.036 (69%) |
