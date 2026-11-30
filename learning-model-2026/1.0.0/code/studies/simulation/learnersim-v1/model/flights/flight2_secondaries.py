"""Flight 2's secondary comparators: the registered scoring of the rivals on half B (Amendment 12 A12.4 items 4 and 6),
ported to learning-simulator (28 Nov 2026).

The flown file held, beside the scoring, the training of eleven benchmark rivals (in process through the state-estimator
benchmark's fit code, and on rented machines through its rented-compute driver, with a sealed transport), the sealed
secondary manifest, its integrity checks and the read-open ordering against flight 2's primary result. Those parts run
the benchmark's code and the programme's git records, which this repository does not hold, so they are not ported: the
rivals' half-B predictions cannot be regenerated from this repository. What is ported is what turns a rival's per-row
predictions into its registered line, unchanged: score_rival (the paired AUC and log-loss contrasts against E3-A12 and
Best-LR at max_iter 1,000 on U and on all rows, with learner-bootstrap intervals; the retention T against E3's and
Best-LR's), rival_string (the SECONDARY line) and score_rivals (NOT RUN, NOT READ (error: <type>), NOT READ
(integrity)), with the registered predictions they are scored against (PREDICTIONS) and the scoring self-test.

Two rivals of the flown roster are not published with the release; they are left out of the roster and of
PREDICTIONS here. Nothing else read them.

The frame a reading needs (`frame`: y, users, U, E3, Best-LR, retention, summarise) was built by flight 2's scorer from
half B's run cache through its sealed door after flight 2's read-open; half B has been read once and is not read again,
so the port is checked on the self-test's synthetic frame only (README.md in this folder).

    python3 flight2_secondaries.py --selftest     # the scoring self-test (synthetic; no data)
"""
from __future__ import annotations

import json
import sys

DEEP = ("AKT", "simpleKT", "IEKT", "DKT", "LPKT")
NON_DEEP = ("BKT", "PFA", "Elo-g", "running-proportion")
ROSTER = DEEP + NON_DEEP
IEKT_BAND = 1.69e-2               # IEKT's A5000 device band: a contrast within 2x it is device-sensitive
PRED_KEYS = ("auc_minus_e3", "auc_minus_bestlr1000", "logloss_minus_e3", "logloss_minus_bestlr1000", "retention_T")

# Each rostered rival's registered predictions on half B (A12.4; the benchmark design's section 11), as the flown file
# held them (its PLACEHOLDERS["PREDICTIONS"], filled from the roster records), less the two rivals the release does not
# publish.
PREDICTIONS = {'basis': 'unpaired half-A / bridge06 fold means; not Q1 readings',
     'rule': "direction: the sign both corpora share, else half A's (half B's own tutor); p: .95 if the smaller |d| >= "
             '.01,\n'
             '.85 if >= .003, .65 below, .55 if the corpora disagree in sign; size band: [min - w, max + w] with\n'
             'w = max(.003, |dA - dB| / 2), or report-only for a device-sensitive rival (IEKT: within 2x its band '
             '1.69e-2).',
     'scoring': "direction: the sign of half B's paired point estimate on all rows of the rival's test rows (U "
                'reported beside it); size: inside or outside the band, or report-only; T: sign and band on U and on '
                "all rows, the no-clock side, the absorbed share of Best-LR's deficit for a rival that passed F2, NOT "
                'READ (gap floor) for a time-reading rival without an F2 pass; a T prediction marked report-only by '
                'the separability check is printed and not scored',
     'e3_in_sample_advantage': {'range_auc': [0.015552336638778197, 0.018406791833904146],
                                'basis': 'measure B: the KDD-chosen choices (EB item pooling + the gap term) gain this '
                                         'much more AUC on the KDD pair than on EDM Cup; measure A (cross-corpus '
                                         'standing per rival, range [-0.0592, +0.0078]) is dominated by corpus '
                                         'differences and is a description only',
                                'measure_A_range': [-0.0591679526085801, 0.007807323568616575]},
     'AKT': {'auc_minus_e3': {'described': [0.0121, 0.0141],
                              'described_unrounded': [0.01211326731548168, 0.014088625548131395],
                              'predict': '> 0',
                              'p': 0.95,
                              'size': [0.00911326731548168, 0.017088625548131394],
                              'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'auc_minus_bestlr1000': {'described': [0.0109, 0.0119],
                                      'described_unrounded': [0.010861584220640985, 0.011881803704253291],
                                      'predict': '> 0',
                                      'p': 0.95,
                                      'size': [0.007861584220640986, 0.01488180370425329],
                                      'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_e3': {'described': [-0.0056, -0.0102],
                                  'described_unrounded': [-0.005604752643596167, -0.010223011050899622],
                                  'predict': '< 0',
                                  'p': 0.85,
                                  'size': [-0.013223011050899621, -0.002604752643596167],
                                  'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_bestlr1000': {'described': [-0.0053, -0.008],
                                          'described_unrounded': [-0.005330543931085674, -0.00797099911914656],
                                          'predict': '< 0',
                                          'p': 0.85,
                                          'size': [-0.01097099911914656, -0.002330543931085674],
                                          'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'retention_T': {'clock': 'none',
                             'side': "Best-LR's (no clock)",
                             'U': {'sign': '< 0', 'band': [-0.09, -0.05]},
                             'all': {'sign': '< 0', 'band': [-0.095, -0.055]},
                             'separability': 'report-only',
                             'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                           "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                           'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item 2), '
                                           "+-.02 (the U band's half-width) gives [-.095, -.055]; unscaled (no "
                                           'G1-world fit of this rival)'}},
     'simpleKT': {'auc_minus_e3': {'described': [0.0101, 0.0139],
                                   'described_unrounded': [0.010113375769602584, 0.01394562074742045],
                                   'predict': '> 0',
                                   'p': 0.95,
                                   'size': [0.007113375769602584, 0.01694562074742045],
                                   'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                  'auc_minus_bestlr1000': {'described': [0.0089, 0.0117],
                                           'described_unrounded': [0.00886169267476189, 0.011738798903542347],
                                           'predict': '> 0',
                                           'p': 0.85,
                                           'size': [0.0058616926747618895, 0.014738798903542346],
                                           'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                  'logloss_minus_e3': {'described': [0.0002, -0.0101],
                                       'described_unrounded': [0.00016793878101617477, -0.010059269189888975],
                                       'predict': '> 0',
                                       'p': 0.55,
                                       'size': [-0.01517287317534155, 0.00528154276646875],
                                       'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                  'logloss_minus_bestlr1000': {'described': [0.0004, -0.0078],
                                               'described_unrounded': [0.0004421474935266678, -0.007807257258135913],
                                               'predict': '> 0',
                                               'p': 0.55,
                                               'size': [-0.011931959633967204, 0.0045668498693579584],
                                               'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                  'retention_T': {'clock': 'none',
                                  'side': "Best-LR's (no clock)",
                                  'U': {'sign': '< 0', 'band': [-0.09, -0.05]},
                                  'all': {'sign': '< 0', 'band': [-0.095, -0.055]},
                                  'separability': 'report-only',
                                  'band_basis': 'flight 2 registration '
                                                '(reviews/2026-11-07-flight2-registration-DRAFT.md, section 5 priors): '
                                                "Best-LR T(U) in [-.09, -.05] (p .75); half A's real Best-LR T(all) "
                                                '-.0749 [-.0810, -.0689] (same file, known results item 2), +-.02 (the '
                                                "U band's half-width) gives [-.095, -.055]; unscaled (no G1-world fit "
                                                'of this rival)'}},
     'IEKT': {'auc_minus_e3': {'described': [0.0013, 0.0028],
                               'described_unrounded': [0.0013047082530205367, 0.0028368594672691927],
                               'predict': '> 0',
                               'p': 0.65,
                               'size': 'report-only',
                               'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'auc_minus_bestlr1000': {'described': [0.0001, 0.0006],
                                       'described_unrounded': [5.3025158179842435e-05, 0.0006300376233910887],
                                       'predict': '> 0',
                                       'p': 0.65,
                                       'size': 'report-only',
                                       'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'logloss_minus_e3': {'described': [0.0006, -0.0016],
                                   'described_unrounded': [0.0006050962940483129, -0.0016374139307908653],
                                   'predict': '> 0',
                                   'p': 0.55,
                                   'size': 'report-only',
                                   'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'logloss_minus_bestlr1000': {'described': [0.0009, 0.0006],
                                           'described_unrounded': [0.000879305006558806, 0.0006145980009621965],
                                           'predict': '> 0',
                                           'p': 0.65,
                                           'size': 'report-only',
                                           'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'retention_T': {'clock': 'none',
                              'side': "Best-LR's (no clock)",
                              'U': {'sign': '< 0', 'band': [-0.09, -0.05]},
                              'all': {'sign': '< 0', 'band': [-0.095, -0.055]},
                              'separability': 'report-only',
                              'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                            "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                            'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item 2), '
                                            "+-.02 (the U band's half-width) gives [-.095, -.055]; unscaled (no "
                                            'G1-world fit of this rival)'},
              'device_note': 'A5000 band 1.69e-2: an IEKT contrast within 2x the band is reported device-sensitive'},
     'DKT': {'auc_minus_e3': {'described': [-0.0107, -0.0043],
                              'described_unrounded': [-0.01066745686018944, -0.004252605522335862],
                              'predict': '< 0',
                              'p': 0.85,
                              'size': [-0.013874882529116228, -0.0010451798534090728],
                              'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'auc_minus_bestlr1000': {'described': [-0.0119, -0.0065],
                                      'described_unrounded': [-0.011919139955030134, -0.006459427366213966],
                                      'predict': '< 0',
                                      'p': 0.85,
                                      'size': [-0.014919139955030133, -0.0034594273662139656],
                                      'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_e3': {'described': [0.0122, 0.0042],
                                  'described_unrounded': [0.012183716380310017, 0.004212995393937602],
                                  'predict': '> 0',
                                  'p': 0.85,
                                  'size': [0.00022763490075139448, 0.016169076873496224],
                                  'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_bestlr1000': {'described': [0.0125, 0.0065],
                                          'described_unrounded': [0.01245792509282051, 0.006465007325690664],
                                          'predict': '> 0',
                                          'p': 0.85,
                                          'size': [0.0034650073256906637, 0.015457925092820509],
                                          'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'retention_T': {'clock': 'none',
                             'side': "Best-LR's (no clock)",
                             'U': {'sign': '< 0', 'band': [-0.09, -0.05]},
                             'all': {'sign': '< 0', 'band': [-0.095, -0.055]},
                             'separability': 'report-only',
                             'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                           "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                           'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item 2), '
                                           "+-.02 (the U band's half-width) gives [-.095, -.055]; unscaled (no "
                                           'G1-world fit of this rival)'}},
     'LPKT': {'auc_minus_e3': {'described': [0.0008, 0.0071],
                               'described_unrounded': [0.000783854704454523, 0.007144956349745102],
                               'predict': '> 0',
                               'p': 0.65,
                               'size': [-0.0023966961181907664, 0.010325507172390391],
                               'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'auc_minus_bestlr1000': {'described': [-0.0005, 0.0049],
                                       'described_unrounded': [-0.0004678283903861713, 0.004938134505866998],
                                       'predict': '< 0',
                                       'p': 0.55,
                                       'size': [-0.0034678283903861714, 0.007938134505866997],
                                       'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'logloss_minus_e3': {'described': [0.0025, -0.0049],
                                   'described_unrounded': [0.002459984636844159, -0.0048946745135273195],
                                   'predict': '> 0',
                                   'p': 0.55,
                                   'size': [-0.008572004088713059, 0.0061373142120298985],
                                   'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'logloss_minus_bestlr1000': {'described': [0.0027, -0.0026],
                                           'described_unrounded': [0.002734193349354652, -0.0026426625817742577],
                                           'predict': '> 0',
                                           'p': 0.55,
                                           'size': [-0.005642662581774258, 0.005734193349354652],
                                           'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
              'retention_T': {'clock': 'none',
                              'side': "Best-LR's (no clock at the return)",
                              'U': {'sign': '< 0', 'band': [-0.09, -0.05]},
                              'all': {'sign': '< 0', 'band': [-0.095, -0.055]},
                              'separability': 'report-only',
                              'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                            "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                            'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item 2), '
                                            "+-.02 (the U band's half-width) gives [-.095, -.055]; unscaled (no "
                                            'G1-world fit of this rival)'}},
     'BKT': {'auc_minus_e3': {'described': [-0.0507, -0.0474],
                              'described_unrounded': [-0.05066807833087905, -0.04739579917771819],
                              'predict': '< 0',
                              'p': 0.95,
                              'size': [-0.053668078330879054, -0.04439579917771819],
                              'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'auc_minus_bestlr1000': {'described': [-0.0519, -0.0496],
                                      'described_unrounded': [-0.051919761425719746, -0.049602621021596294],
                                      'predict': '< 0',
                                      'p': 0.95,
                                      'size': [-0.05491976142571975, -0.04660262102159629],
                                      'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_e3': {'described': [0.0378, 0.0245],
                                  'described_unrounded': [0.037844057128486486, 0.02453745418575426],
                                  'predict': '> 0',
                                  'p': 0.95,
                                  'size': [0.017884152714388146, 0.0444973585998526],
                                  'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_bestlr1000': {'described': [0.0381, 0.0268],
                                          'described_unrounded': [0.03811826584099698, 0.02678946611750732],
                                          'predict': '> 0',
                                          'p': 0.95,
                                          'size': [0.021125066255762492, 0.04378266570274181],
                                          'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'retention_T': {'clock': 'none',
                             'side': "Best-LR's (no clock)",
                             'U': {'sign': '< 0', 'band': [-0.102, -0.057]},
                             'all': {'sign': '< 0', 'band': [-0.108, -0.063]},
                             'separability': 'discriminating',
                             'separability_ratio': 76.01708610215451,
                             'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                           "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                           'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item 2), '
                                           "+-.02 (the U band's half-width) gives [-.095, -.055]; scaled by this "
                                           "rival's G1-world T over Best-LR's at 691 learners (ratio 1.136, "
                                           'bench_sep)'}},
     'PFA': {'auc_minus_e3': {'described': [-0.0513, -0.0439],
                              'described_unrounded': [-0.05131640488279199, -0.04392182538657785],
                              'predict': '< 0',
                              'p': 0.95,
                              'size': [-0.05501369463089906, -0.04022453563847078],
                              'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'auc_minus_bestlr1000': {'described': [-0.0526, -0.0461],
                                      'described_unrounded': [-0.05256808797763268, -0.046128647230455955],
                                      'predict': '< 0',
                                      'p': 0.95,
                                      'size': [-0.05578780835122105, -0.04290892685686759],
                                      'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_e3': {'described': [0.0376, 0.0249],
                                  'described_unrounded': [0.03764568544135194, 0.02492433324112514],
                                  'predict': '> 0',
                                  'p': 0.95,
                                  'size': [0.01856365714101174, 0.04400636154146534],
                                  'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'logloss_minus_bestlr1000': {'described': [0.0379, 0.0272],
                                          'described_unrounded': [0.03791989415386243, 0.027176345172878202],
                                          'predict': '> 0',
                                          'p': 0.95,
                                          'size': [0.021804570682386087, 0.04329166864435455],
                                          'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
             'retention_T': {'clock': 'none',
                             'side': "Best-LR's (no clock)",
                             'U': {'sign': '< 0', 'band': [-0.103, -0.057]},
                             'all': {'sign': '< 0', 'band': [-0.109, -0.063]},
                             'separability': 'discriminating',
                             'separability_ratio': 71.86157345597887,
                             'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                           "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                           'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item 2), '
                                           "+-.02 (the U band's half-width) gives [-.095, -.055]; scaled by this "
                                           "rival's G1-world T over Best-LR's at 691 learners (ratio 1.148, "
                                           'bench_sep)'}},
     'Elo-g': {'auc_minus_e3': {'described': [-0.0101, -0.0097],
                                'described_unrounded': [-0.010138816747130353, -0.009666177441047363],
                                'predict': '< 0',
                                'p': 0.85,
                                'size': [-0.013138816747130352, -0.006666177441047363],
                                'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
               'auc_minus_bestlr1000': {'described': [-0.0114, -0.0119],
                                        'described_unrounded': [-0.011390499841971047, -0.011872999284925467],
                                        'predict': '< 0',
                                        'p': 0.95,
                                        'size': [-0.014872999284925466, -0.008390499841971048],
                                        'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
               'logloss_minus_e3': {'described': [0.012, 0.0077],
                                    'described_unrounded': [0.011971500960658965, 0.007656149408023061],
                                    'predict': '> 0',
                                    'p': 0.85,
                                    'size': [0.004656149408023061, 0.014971500960658964],
                                    'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
               'logloss_minus_bestlr1000': {'described': [0.0122, 0.0099],
                                            'described_unrounded': [0.012245709673169458, 0.009908161339776123],
                                            'predict': '> 0',
                                            'p': 0.85,
                                            'size': [0.0069081613397761225, 0.015245709673169457],
                                            'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
               'retention_T': {'clock': 'none',
                               'side': "Best-LR's (no clock)",
                               'U': {'sign': '< 0', 'band': [-0.095, -0.053]},
                               'all': {'sign': '< 0', 'band': [-0.1, -0.058]},
                               'separability': 'discriminating',
                               'separability_ratio': 91.00094009518601,
                               'band_basis': 'flight 2 registration (reviews/2026-11-07-flight2-registration-DRAFT.md, '
                                             "section 5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's real "
                                             'Best-LR T(all) -.0749 [-.0810, -.0689] (same file, known results item '
                                             "2), +-.02 (the U band's half-width) gives [-.095, -.055]; scaled by this "
                                             "rival's G1-world T over Best-LR's at 691 learners (ratio 1.053, "
                                             'bench_sep)'}},
     'running-proportion': {'auc_minus_e3': {'described': [-0.0721, -0.0653],
                                             'described_unrounded': [-0.072127617894443, -0.06525389477203103],
                                             'predict': '< 0',
                                             'p': 0.95,
                                             'size': [-0.07556447945564898, -0.061817033210825045],
                                             'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                            'auc_minus_bestlr1000': {'described': [-0.0734, -0.0675],
                                                     'described_unrounded': [-0.07337930098928369,
                                                                             -0.06746071661590913],
                                                     'predict': '< 0',
                                                     'p': 0.95,
                                                     'size': [-0.0763793009892837, -0.06446071661590913],
                                                     'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                            'logloss_minus_e3': {'described': [0.0728, 0.0638],
                                                 'described_unrounded': [0.07275567486162637, 0.06377910282791766],
                                                 'predict': '> 0',
                                                 'p': 0.95,
                                                 'size': [0.059290816811063296, 0.07724396087848073],
                                                 'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                            'logloss_minus_bestlr1000': {'described': [0.073, 0.066],
                                                         'described_unrounded': [0.07302988357413687,
                                                                                 0.06603111475967072],
                                                         'predict': '> 0',
                                                         'p': 0.95,
                                                         'size': [0.06253173035243764, 0.07652926798136994],
                                                         'n_folds': {'halfA': [5, 5], 'bridge06': [5, 5]}},
                            'retention_T': {'clock': 'none',
                                            'side': "Best-LR's (no clock)",
                                            'U': {'sign': '< 0', 'band': [-0.106, -0.059]},
                                            'all': {'sign': '< 0', 'band': [-0.112, -0.065]},
                                            'separability': 'discriminating',
                                            'separability_ratio': 75.67190932278551,
                                            'band_basis': 'flight 2 registration '
                                                          '(reviews/2026-11-07-flight2-registration-DRAFT.md, section '
                                                          "5 priors): Best-LR T(U) in [-.09, -.05] (p .75); half A's "
                                                          'real Best-LR T(all) -.0749 [-.0810, -.0689] (same file, '
                                                          "known results item 2), +-.02 (the U band's half-width) "
                                                          "gives [-.095, -.055]; scaled by this rival's G1-world T "
                                                          "over Best-LR's at 691 learners (ratio 1.176, bench_sep)"}},
     'order_described': [['AKT', 0.814818758719522, 0.8148951804773163],
                         ['simpleKT', 0.8128188671736429, 0.8147521756766054],
                         ['LPKT', 0.8034893461084949, 0.8079515112789301],
                         ['IEKT', 0.8040101996570609, 0.8036434143964541],
                         ['Best-LR-iter1000', 0.803957174498881, 0.8030133767730631],
                         ['E3-A12', 0.8027054914040403, 0.800806554929185],
                         ['DKT', 0.7920380345438509, 0.7965539494068491],
                         ['Elo-g', 0.79256667465691, 0.7911403774881376],
                         ['PFA', 0.7513890865212484, 0.7568847295426071],
                         ['BKT', 0.7520374130731613, 0.7534107557514668],
                         ['running-proportion', 0.7305778735095974, 0.7355526601571539]]}


def _auc(y, p) -> float:
    from scipy.stats import rankdata
    y = y.astype(bool)
    n1, n0 = int(y.sum()), int((~y).sum())
    if not n1 or not n0:
        return float("nan")
    r = rankdata(p)
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def _logloss(y, p) -> float:
    import numpy as np
    q = np.clip(p, 1e-15, 1 - 1e-15)
    return float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q)))


METRICS = {"auc": _auc, "logloss": _logloss}


def _learner_ci(users, fn, B: int = 200, seed: int = 3) -> list:
    """A 95% percentile interval for fn(rows) over learner resamples (learners drawn with replacement, every row of a
    drawn learner kept): the learner is the unit the folds assign (CLAUDE.md: permute the assigned unit)."""
    import numpy as np
    u, inv = np.unique(users, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    starts = np.r_[0, np.cumsum(np.bincount(inv))]
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        pick = rng.integers(0, len(u), len(u))
        ix = np.concatenate([order[starts[k]:starts[k + 1]] for k in pick])
        vals.append(fn(ix))
    v = np.asarray(vals, dtype=float)
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [float("nan")] * 2


def _verdict_dir(d: float, predict: str) -> str:
    if d != d:                                                    # NaN
        return "NOT READ (error: nan)"
    return "RIGHT" if (d > 0) == (predict == "> 0") and d != 0 else "WRONG"


def score_rival(name: str, p, frame: dict, spec: dict, device: str | None = None) -> dict:
    """One OK rival, scored as registered (DESIGN section 11): on the rival's own test rows (every half-B learner's rows
    after its first; the first rows carry no prediction), PAIRED with E3-A12 and Best-LR at max_iter 1,000 on exactly
    those rows, on U and on all rows: AUC and log loss differences with learner-bootstrap 95% intervals, each direction
    scored on all rows' point estimate, each size band inside or outside (or report-only); IEKT's contrasts within 2x
    its device band labelled device-sensitive; the retention T on U and on all rows (frame['retention'], the scorer's
    retention_on on the judged context, masked to the same rows), against E3's and Best-LR's T on those rows: its sign
    and band, the no-clock side, the absorbed share of Best-LR's deficit for a rival that passed F2, NOT READ (gap floor)
    for one that failed it; report-only when the separability check said so. Aggregates only."""
    import numpy as np
    y, users = frame["y"], frame["users"]
    rows = np.isfinite(p)
    out = {"rival": name, "rows_scored": int(rows.sum()), "contrasts": {}, "T": {}}
    for sname, smask in (("U", frame["U"]), ("all", np.ones(len(y), bool))):
        m = np.flatnonzero(rows & smask)
        ys, us = y[m], users[m]
        for met, fn in METRICS.items():
            for ref, key in (("E3", "e3"), ("Best-LR", "bestlr1000")):
                a, b = p[m], frame[ref][m]
                d = fn(ys, a) - fn(ys, b)
                ci = _learner_ci(us, lambda ix: fn(ys[ix], a[ix]) - fn(ys[ix], b[ix]))
                out["contrasts"].setdefault(f"{met}_minus_{key}", {})[sname] = {"d": d, "ci": ci, "n_rows": len(m)}
    for k, c in out["contrasts"].items():
        sp = spec[k]
        d = c["all"]["d"]
        c["direction"] = _verdict_dir(d, sp["predict"])
        c["predicted"] = {"predict": sp["predict"], "p": sp["p"], "size": sp["size"]}
        c["size"] = ("report-only" if sp["size"] == "report-only" else
                     "INSIDE" if sp["size"][0] <= d <= sp["size"][1] else "OUTSIDE")
        if name == "IEKT" and abs(d) < 2 * IEKT_BAND:
            c["label"] = f"device-sensitive (within 2x the A5000 band {IEKT_BAND:g}; trained on {device or '?'})"
    ts = spec["retention_T"]
    if ts["clock"] == "reads" and ts.get("f2") != "PASS":     # failed F2, or F2 not run: no T prediction
        out["T"] = {"string": "NOT READ (gap floor)"}
    else:
        for sname, smask in (("U", frame["U"]), ("all", None)):
            mask = rows if smask is None else rows & smask
            summ, Ds = frame["retention"]({name: np.where(rows, p, 0.5), "E3": frame["E3"],
                                           "Best-LR": frame["Best-LR"]}, mask)
            t, te, tb = summ[name]["T"], summ["E3"]["T"], summ["Best-LR"]["T"]
            x = {"T": t, "ci": summ[name]["ci"], "T_E3": te, "T_Best-LR": tb,
                 "rival_minus_E3": frame["summarise"](Ds[name] - Ds["E3"])}
            pr = ts[sname]
            x["sign"] = _verdict_dir(t, pr["sign"])
            x["band"] = "INSIDE" if pr["band"][0] <= t <= pr["band"][1] else "OUTSIDE"
            if ts["clock"] == "none":
                x["side"] = "Best-LR" if abs(t - tb) < abs(t - te) else "E3"
                x["side_reading"] = "RIGHT" if x["side"] == "Best-LR" else "WRONG"
                x["label"] = "(no clock)"
            else:
                share = (1 - t / tb) if tb < 0 else None
                x["absorbed_share"] = share
                x["absorbed"] = ("NOT READ (Best-LR's T is not negative)" if share is None else
                                 "INSIDE" if ts["absorbs"][0] <= share <= ts["absorbs"][1] else "OUTSIDE")
            x["scored"] = ts["separability"] == "discriminating"
            if not x["scored"]:
                x["label"] = (x.get("label", "") + " (report only: not separable at half B's size)").strip()
            out["T"][sname] = x
    return out


def rival_string(r: dict) -> str:
    f = lambda v: f"{v:+.4f}"  # noqa: E731
    parts = []
    for k, c in r["contrasts"].items():
        a = c["all"]
        parts.append(f"{k} {f(a['d'])} [{f(a['ci'][0])}, {f(a['ci'][1])}] {c['direction']}"
                     + (f" {c['label'].split(' (')[0]}" if c.get("label") else ""))
    T = r["T"]
    if "string" in T:
        parts.append(f"T {T['string']}")
    else:
        parts += [f"T {s} {f(T[s]['T'])} [{f(T[s]['ci'][0])}, {f(T[s]['ci'][1])}] {T[s]['sign']}"
                  + (f" {T[s]['label']}" if T[s].get("label") else "") for s in ("U", "all")]
    return f"SECONDARY {r['rival']}: " + "; ".join(parts)


def score_rivals(frame: dict | None, states: dict, preds: dict, spec: dict, devices: dict | None = None,
                 frame_error: str | None = None, roster: dict | None = None) -> dict:
    """Item 4 and 6: every rostered rival's line. OK rivals are scored (score_rival, each guarded); NOT RUN stays NOT
    RUN; ERROR <type> reads NOT READ (error: <type>); NOT READ (integrity) stays; a scoring exception, or a frame that
    could not be built, reads NOT READ (error: <type>); a rival not ROSTERED (roster: {rival: why}) reads
    NOT RUN (not rostered: <why>) and is never scored. Outside the verdict, every suffix and every tier."""
    out = {}
    roster = roster or {}
    for r in ROSTER:
        st = states.get(r, "NOT RUN")
        if r in roster:
            out[r] = {"string": f"SECONDARY {r}: NOT RUN (not rostered: {roster[r]})"}
        elif st == "OK" and r not in spec:
            out[r] = {"string": f"SECONDARY {r}: NOT READ (error: no registered prediction)"}
        elif st == "OK" and frame_error:
            out[r] = {"string": f"SECONDARY {r}: NOT READ (error: {frame_error})"}
        elif st == "OK":
            try:
                out[r] = score_rival(r, preds[r], frame, spec[r], (devices or {}).get(r))
                out[r]["string"] = rival_string(out[r])
            except Exception as e:  # noqa: BLE001
                out[r] = {"string": f"SECONDARY {r}: NOT READ (error: {type(e).__name__})"}
        elif str(st).startswith("ERROR "):
            out[r] = {"string": f"SECONDARY {r}: NOT READ (error: {st[6:]})"}
        else:
            out[r] = {"string": f"SECONDARY {r}: {st}"}
        out[r]["role"] = "SECONDARY comparator (order W): never in the verdict, a suffix or a tier (A12.4 item 6)"
    return out


def _scoring_selftest() -> dict:
    """score_rivals and score_rival on SYNTHETIC stand-ins (no half-B value): planted differences found with the right
    sign, the strings of item 6, IEKT's label, the T rules (no-clock side, gap floor, report-only)."""
    import numpy as np
    rng = np.random.default_rng(7)
    L, per = 300, 40
    users = np.repeat(np.arange(L), per)
    n = len(users)
    q = 1 / (1 + np.exp(-rng.normal(0, 1.2, n)))
    y = (rng.random(n) < q).astype(float)
    gap = rng.random(n) < 0.3
    first = np.r_[True, users[1:] != users[:-1]]

    def retention(pd, mask):                     # a stand-in for retention_on: gap minus same-session mean residual
        out, Ds = {}, {}
        has = [u for u in range(L) if ((users == u) & gap & mask).any() and ((users == u) & ~gap & mask).any()]
        for k, pv in pd.items():
            res = y - pv
            D = np.array([res[(users == u) & gap & mask].mean() - res[(users == u) & ~gap & mask].mean()
                          for u in has])
            Ds[k] = D
            out[k] = {"T": float(D.mean()), "ci": [float(D.mean() - 2 * D.std() / L ** .5),
                                                     float(D.mean() + 2 * D.std() / L ** .5)]}
        return out, Ds
    noise = lambda s: np.clip(q + rng.normal(0, s, n), 1e-4, 1 - 1e-4)  # noqa: E731
    frame = {"y": y, "users": users, "U": (users % 2) == 0, "E3": noise(0.15), "Best-LR": noise(0.152),
             "retention": retention, "summarise": lambda D: {"T": float(D.mean()), "ci": [0.0, 0.0]}, "n": n}
    good, bad = noise(0.05), noise(0.30)
    good[first], bad[first] = np.nan, np.nan
    sz = [0.0, 0.5]
    spec_c = lambda d: {k: {"predict": d, "p": 0.8, "size": sz if k.startswith("auc") else "report-only"}  # noqa
                        for k in PRED_KEYS[:4]}
    tb = lambda clock, sep="discriminating", f2=None: {  # noqa: E731
        "clock": clock, "f2": f2, "separability": sep, "absorbs": [0.0, 1.0],
        "U": {"sign": "< 0", "band": [-1, 1]}, "all": {"sign": "< 0", "band": [-1, 1]}}
    spec = {r: {**spec_c("> 0"), "retention_T": tb("none")} for r in ROSTER}
    spec["DKT"] = {**spec_c("> 0"), "retention_T": tb("none", "report-only")}
    spec["LPKT"] = {**spec_c("> 0"), "retention_T": tb("reads", f2="FAIL")}
    spec["TEST-F2pass"] = {**spec_c("> 0"), "retention_T": tb("reads", f2="PASS")}
    states = {r: "OK" for r in ROSTER}
    states.update({"BKT": "NOT RUN", "PFA": "ERROR fit", "Elo-g": "NOT READ (integrity)"})
    blr_like = frame["Best-LR"].copy()
    blr_like[first] = np.nan
    preds = {r: good for r in ROSTER}
    iekt = np.clip(frame["E3"] + rng.normal(0, 0.002, n), 1e-4, 1 - 1e-4)
    iekt[first] = np.nan
    preds.update({"DKT": bad, "IEKT": iekt, "TEST-noclock": blr_like, "TEST-F2pass": good,
                  "running-proportion": "not an array"})
    res = score_rivals(frame, states, preds, spec, {"IEKT": "cpu"})
    nr = score_rivals(frame, {**states, "TEST-noclock": "OK"}, preds, spec, {"IEKT": "cpu"},
                     roster={"TEST-noclock": "TEST reason"})
    sp_e5 = {k: v for k, v in spec.items() if k != "TEST-F2pass"}
    nospec = score_rivals(frame, states, preds, sp_e5, {"IEKT": "cpu"})
    c = {}
    a = res["AKT"]["contrasts"]
    c["a better rival's AUC and log-loss differences found with the right sign"] = (
        a["auc_minus_e3"]["direction"] == "RIGHT" and a["auc_minus_e3"]["all"]["d"] > 0
        and a["logloss_minus_e3"]["all"]["d"] < 0 and a["auc_minus_bestlr1000"]["all"]["ci"][0] > 0)
    d = res["DKT"]["contrasts"]["auc_minus_e3"]
    c["a worse rival predicted better reads WRONG"] = d["direction"] == "WRONG" and d["all"]["d"] < 0
    c["paired on the rival's own rows only"] = (a["auc_minus_e3"]["all"]["n_rows"] == int((~first).sum())
                                                 and res["AKT"]["rows_scored"] == int((~first).sum()))
    c["item 6: NOT RUN, NOT READ (error: <type>), NOT READ (integrity)"] = (
        res["BKT"]["string"] == "SECONDARY BKT: NOT RUN"
        and res["PFA"]["string"] == "SECONDARY PFA: NOT READ (error: fit)"
        and res["Elo-g"]["string"] == "SECONDARY Elo-g: NOT READ (integrity)"
        and res["running-proportion"]["string"].startswith("SECONDARY running-proportion: NOT READ (error: "))
    c["IEKT's contrasts within 2x its band labelled device-sensitive"] = all(
        x.get("label", "").startswith("device-sensitive") for x in res["IEKT"]["contrasts"].values()) and not any(
        "label" in x for x in res["AKT"]["contrasts"].values())
    c["a time-reading rival that failed F2 reads NOT READ (gap floor)"] = (
        res["LPKT"]["T"] == {"string": "NOT READ (gap floor)"})
    c["a T marked report-only is printed, not scored"] = (res["DKT"]["T"]["U"]["scored"] is False
                                                          and res["AKT"]["T"]["U"]["scored"] is True)
    c["a no-clock rival with Best-LR's residuals reads on Best-LR's side"] = (
        res["TEST-noclock"]["T"]["all"]["side"] == "Best-LR" and res["TEST-noclock"]["T"]["all"]["label"] == "(no clock)")
    c["a rival that passed F2 carries its absorbed share"] = "absorbed" in res["TEST-F2pass"]["T"]["U"]
    c["a rival not rostered reads NOT RUN (not rostered: <why>), never scored, even with predictions"] = (
        nr["TEST-noclock"]["string"] == "SECONDARY TEST-noclock: NOT RUN (not rostered: TEST reason)"
        and "contrasts" not in nr["TEST-noclock"])
    c["an OK rival with no registered prediction is not scored"] = (
        nospec["TEST-F2pass"]["string"] == "SECONDARY TEST-F2pass: NOT READ (error: no registered prediction)")
    spec_nr = {**spec, "TEST-F2pass": {**spec_c("> 0"), "retention_T": tb("reads", f2="NOT RUN")}}
    c["a time-reading rival whose F2 was not run reads NOT READ (gap floor)"] = (
        score_rival("TEST-F2pass", good, frame, spec_nr["TEST-F2pass"])["T"] == {"string": "NOT READ (gap floor)"})
    ferr = score_rivals(None, {r: "OK" for r in ROSTER}, {}, spec, frame_error="ValueError")
    c["a frame that cannot be built reads NOT READ (error: <type>) for every OK rival"] = all(
        v["string"].endswith("NOT READ (error: ValueError)") for v in ferr.values())
    c["aggregates only"] = len(json.dumps(res, default=float)) < 200_000
    return {"pass": all(c.values()), "checks": c}


def scoring_selftest() -> dict:
    """The registered scoring self-test. The flown test used two rivals this public copy does not carry (a no-clock
    rival reading Best-LR's residuals and a time-reading rival that passed F2); two stand-in names play those roles, on
    the same synthetic values, so every check of the flown test is kept."""
    global ROSTER
    saved = ROSTER
    ROSTER = ROSTER + ("TEST-noclock", "TEST-F2pass")
    try:
        return _scoring_selftest()
    finally:
        ROSTER = saved



def main(argv):
    if "--selftest" in argv:
        r = scoring_selftest()
        print(json.dumps(r, indent=1, default=str))
        return 0 if r["pass"] else 1
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
