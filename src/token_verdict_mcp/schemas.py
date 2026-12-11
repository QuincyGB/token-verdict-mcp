"""JSON Schemas for Token Verdict's four priced routes — copied verbatim
from the service's own discovery module (app/discovery.py in
QuincyGB/token-verdict, 2026-12-11 route prune). Keep these in sync
with the service, never fork them.
"""

ROUTE_SCHEMAS = {'/v1/batch-verdict': {'input': {'properties': {'mode': {'description': 'Optional '
                                                                        'response '
                                                                        'mode, default '
                                                                        "'full'. "
                                                                        "'full' "
                                                                        'returns every '
                                                                        'per-token '
                                                                        'verdict in '
                                                                        'full '
                                                                        '(signals, '
                                                                        'take, market '
                                                                        'data). '
                                                                        "'compact' "
                                                                        'returns '
                                                                        'per-token '
                                                                        'address, '
                                                                        'symbol, '
                                                                        'verdict and '
                                                                        'score (plus '
                                                                        'the reason '
                                                                        'for UNKNOWN '
                                                                        'entries) and '
                                                                        'the summary '
                                                                        'counts — the '
                                                                        'same screen, '
                                                                        'a smaller '
                                                                        'response.',
                                                         'enum': ['full', 'compact'],
                                                         'type': 'string'},
                                                'token_addresses': {'description': '1-25 '
                                                                                   'Base '
                                                                                   'token '
                                                                                   'contract '
                                                                                   'addresses '
                                                                                   '(0x...). '
                                                                                   'Duplicates '
                                                                                   'are '
                                                                                   'screened '
                                                                                   'once.',
                                                                    'items': {'type': 'string'},
                                                                    'maxItems': 25,
                                                                    'minItems': 1,
                                                                    'type': 'array'}},
                                 'required': ['token_addresses'],
                                 'type': 'object'},
                       'output': {'properties': {'chain': {'const': 'base',
                                                           'type': 'string'},
                                                 'evaluated_count': {'type': 'integer'},
                                                 'mode': {'description': 'The response '
                                                                         'mode that '
                                                                         'produced '
                                                                         'this result '
                                                                         '(echo of the '
                                                                         "request's "
                                                                         "mode, 'full' "
                                                                         'when '
                                                                         'omitted). '
                                                                         'Compact '
                                                                         'entries '
                                                                         'carry '
                                                                         'address/status/symbol/verdict/score/reason '
                                                                         'only.',
                                                          'enum': ['full', 'compact'],
                                                          'type': 'string'},
                                                 'not_checked': {'type': 'string'},
                                                 'requested_count': {'maximum': 25,
                                                                     'minimum': 1,
                                                                     'type': 'integer'},
                                                 'results': {'description': 'Evaluated '
                                                                            'tokens '
                                                                            'riskiest '
                                                                            'first; '
                                                                            'UNKNOWN '
                                                                            'entries '
                                                                            'last',
                                                             'items': {'properties': {'address': {'type': 'string'},
                                                                                      'reason': {'description': 'Why '
                                                                                                                'the '
                                                                                                                'token '
                                                                                                                'is '
                                                                                                                'UNKNOWN '
                                                                                                                '(set '
                                                                                                                'only '
                                                                                                                'when '
                                                                                                                'status '
                                                                                                                'is '
                                                                                                                'unknown)',
                                                                                                 'type': ['string',
                                                                                                          'null']},
                                                                                      'score': {'maximum': 100,
                                                                                                'minimum': 0,
                                                                                                'type': ['number',
                                                                                                         'null']},
                                                                                      'signals': {'items': {'properties': {'detail': {'type': 'string'},
                                                                                                                           'name': {'type': 'string'},
                                                                                                                           'score': {'maximum': 100,
                                                                                                                                     'minimum': 0,
                                                                                                                                     'type': 'integer'},
                                                                                                                           'weight': {'type': 'number'}},
                                                                                                            'required': ['name',
                                                                                                                         'score',
                                                                                                                         'weight',
                                                                                                                         'detail'],
                                                                                                            'type': 'object'},
                                                                                                  'type': 'array'},
                                                                                      'status': {'enum': ['ok',
                                                                                                          'unknown'],
                                                                                                 'type': 'string'},
                                                                                      'symbol': {'description': 'Compact '
                                                                                                                'mode '
                                                                                                                'only: '
                                                                                                                'the '
                                                                                                                "token's "
                                                                                                                'symbol '
                                                                                                                '(null '
                                                                                                                'when '
                                                                                                                'the '
                                                                                                                'token '
                                                                                                                'is '
                                                                                                                'UNKNOWN)',
                                                                                                 'type': ['string',
                                                                                                          'null']},
                                                                                      'take': {'type': ['string',
                                                                                                        'null']},
                                                                                      'token': {'type': ['object',
                                                                                                         'null']},
                                                                                      'verdict': {'enum': ['SOLID',
                                                                                                           'CAUTION',
                                                                                                           'DANGER',
                                                                                                           'UNKNOWN'],
                                                                                                  'type': 'string'}},
                                                                       'required': ['address',
                                                                                    'status',
                                                                                    'verdict'],
                                                                       'type': 'object'},
                                                             'type': 'array'},
                                                 'summary': {'properties': {'CAUTION': {'type': 'integer'},
                                                                            'DANGER': {'type': 'integer'},
                                                                            'SOLID': {'type': 'integer'},
                                                                            'UNKNOWN': {'type': 'integer'}},
                                                             'required': ['SOLID',
                                                                          'CAUTION',
                                                                          'DANGER',
                                                                          'UNKNOWN'],
                                                             'type': 'object'},
                                                 'unique_count': {'type': 'integer'},
                                                 'unknown_count': {'type': 'integer'}},
                                  'required': ['chain',
                                               'requested_count',
                                               'unique_count',
                                               'evaluated_count',
                                               'unknown_count',
                                               'summary',
                                               'results'],
                                  'type': 'object'}},
 '/v1/pre-trade': {'input': {'properties': {'chain': {'default': 'base',
                                                      'description': 'Chain of the '
                                                                     'token leg. '
                                                                     'Wallet/allowance '
                                                                     'legs are '
                                                                     'Base-only: '
                                                                     'supplying '
                                                                     'wallet_address '
                                                                     'requires chain '
                                                                     'base.',
                                                      'enum': ['base',
                                                               'ethereum',
                                                               'solana'],
                                                      'type': 'string'},
                                            'mode': {'description': 'Optional response '
                                                                    'mode, default '
                                                                    "'full'. 'full' "
                                                                    'returns every leg '
                                                                    'in full (signals, '
                                                                    'market data, '
                                                                    'sanctions and '
                                                                    'poisoning '
                                                                    'detail). '
                                                                    "'compact' returns "
                                                                    'the decision, the '
                                                                    'worst leg, and '
                                                                    'one summary per '
                                                                    'leg (verdict, '
                                                                    'score, headline '
                                                                    'reason) — the '
                                                                    'same computation, '
                                                                    'a smaller '
                                                                    'response.',
                                                     'enum': ['full', 'compact'],
                                                     'type': 'string'},
                                            'spender': {'description': 'Optional '
                                                                       'spender '
                                                                       'contract (Base '
                                                                       '0x...); with '
                                                                       'wallet_address, '
                                                                       'adds the '
                                                                       'allowance leg '
                                                                       'for that '
                                                                       'spender',
                                                        'type': ['string', 'null']},
                                            'token_address': {'description': 'Token '
                                                                             'contract '
                                                                             'address '
                                                                             '(0x...) '
                                                                             'the '
                                                                             'trade '
                                                                             'would '
                                                                             'buy or '
                                                                             'receive',
                                                              'type': 'string'},
                                            'wallet_address': {'description': 'Optional '
                                                                              'counterparty '
                                                                              '/ own '
                                                                              'wallet '
                                                                              '(Base '
                                                                              '0x...) '
                                                                              'to '
                                                                              'check '
                                                                              'for '
                                                                              'sanctions, '
                                                                              'age, '
                                                                              'activity '
                                                                              'and '
                                                                              'poisoning '
                                                                              'signals',
                                                               'type': ['string',
                                                                        'null']}},
                             'required': ['token_address'],
                             'type': 'object'},
                   'output': {'properties': {'abort_reasons': {'items': {'type': 'string'},
                                                               'type': 'array'},
                                             'degraded': {'description': 'True when at '
                                                                         'least one '
                                                                         'leg could '
                                                                         'not be '
                                                                         'evaluated '
                                                                         '(verdict '
                                                                         'then caps at '
                                                                         'CAUTION)',
                                                          'type': 'boolean'},
                                             'legs': {'anyOf': [{'properties': {'allowance': {'properties': {'active_approvals': {'type': ['array',
                                                                                                                                           'string']},
                                                                                                             'allowance_checks_performed': {'type': 'integer'},
                                                                                                             'max_risk': {'enum': ['high',
                                                                                                                                   'medium',
                                                                                                                                   'none',
                                                                                                                                   'unknown'],
                                                                                                                          'type': 'string'},
                                                                                                             'not_checked': {'type': 'string'},
                                                                                                             'owner': {'type': 'string'},
                                                                                                             'spender': {'type': ['string',
                                                                                                                                  'null']},
                                                                                                             'spenders_checked': {'type': 'integer'},
                                                                                                             'status': {'enum': ['ok',
                                                                                                                                 'unknown'],
                                                                                                                        'type': 'string'},
                                                                                                             'summary': {'type': 'string'},
                                                                                                             'tokens_held_checked': {'type': ['integer',
                                                                                                                                              'string']},
                                                                                                             'unlimited_approvals': {'type': ['integer',
                                                                                                                                              'string']}},
                                                                                              'required': ['status'],
                                                                                              'type': 'object'},
                                                                                'token': {'properties': {'detail': {'type': 'string'},
                                                                                                         'risk_score': {'maximum': 100,
                                                                                                                        'minimum': 0,
                                                                                                                        'type': ['number',
                                                                                                                                 'null']},
                                                                                                         'signals': {'items': {'properties': {'detail': {'type': 'string'},
                                                                                                                                              'name': {'type': 'string'},
                                                                                                                                              'score': {'maximum': 100,
                                                                                                                                                        'minimum': 0,
                                                                                                                                                        'type': 'integer'},
                                                                                                                                              'weight': {'type': 'number'}},
                                                                                                                               'required': ['name',
                                                                                                                                            'score',
                                                                                                                                            'weight',
                                                                                                                                            'detail'],
                                                                                                                               'type': 'object'},
                                                                                                                     'type': 'array'},
                                                                                                         'status': {'enum': ['ok',
                                                                                                                             'unknown'],
                                                                                                                    'type': 'string'},
                                                                                                         'take': {'type': ['string',
                                                                                                                           'null']},
                                                                                                         'token': {'properties': {'address': {'type': 'string'},
                                                                                                                                  'chain': {'type': 'string'},
                                                                                                                                  'name': {'type': 'string'},
                                                                                                                                  'symbol': {'type': 'string'}},
                                                                                                                   'type': ['object',
                                                                                                                            'null']},
                                                                                                         'verdict': {'enum': ['SOLID',
                                                                                                                              'CAUTION',
                                                                                                                              'DANGER',
                                                                                                                              None],
                                                                                                                     'type': ['string',
                                                                                                                              'null']}},
                                                                                          'required': ['status'],
                                                                                          'type': 'object'},
                                                                                'wallet': {'properties': {'address': {'type': 'string'},
                                                                                                          'first_activity': {'type': 'string'},
                                                                                                          'not_checked': {'type': 'string'},
                                                                                                          'outgoing_tx_count_nonce': {'type': ['integer',
                                                                                                                                               'null']},
                                                                                                          'poisoning': {'properties': {'signals': {'type': 'array'},
                                                                                                                                       'status': {'enum': ['signals_found',
                                                                                                                                                           'none_found',
                                                                                                                                                           'unknown'],
                                                                                                                                                  'type': 'string'}},
                                                                                                                        'type': 'object'},
                                                                                                          'reasons': {'type': 'array'},
                                                                                                          'risk_score': {'maximum': 100,
                                                                                                                         'minimum': 0,
                                                                                                                         'type': ['number',
                                                                                                                                  'null']},
                                                                                                          'sanctions': {'properties': {'matched': {'type': ['boolean',
                                                                                                                                                            'null']},
                                                                                                                                       'snapshot_date': {'type': ['string',
                                                                                                                                                                  'null']},
                                                                                                                                       'status': {'enum': ['matched',
                                                                                                                                                           'no_match',
                                                                                                                                                           'unknown'],
                                                                                                                                                  'type': 'string'}},
                                                                                                                        'type': 'object'},
                                                                                                          'status': {'enum': ['ok',
                                                                                                                              'unknown'],
                                                                                                                     'type': 'string'},
                                                                                                          'verdict': {'enum': ['SAFE',
                                                                                                                               'CAUTION',
                                                                                                                               'AVOID',
                                                                                                                               None],
                                                                                                                      'type': ['string',
                                                                                                                               'null']},
                                                                                                          'wallet_age_days': {'type': ['integer',
                                                                                                                                       'null']}},
                                                                                           'required': ['status'],
                                                                                           'type': 'object'}},
                                                                 'required': ['token'],
                                                                 'type': 'object'},
                                                                {'items': {'properties': {'headline': {'type': 'string'},
                                                                                          'leg': {'enum': ['token',
                                                                                                           'wallet',
                                                                                                           'allowance'],
                                                                                                  'type': 'string'},
                                                                                          'score': {'maximum': 100,
                                                                                                    'minimum': 0,
                                                                                                    'type': ['number',
                                                                                                             'null']},
                                                                                          'status': {'enum': ['ok',
                                                                                                              'unknown'],
                                                                                                     'type': 'string'},
                                                                                          'verdict': {'type': ['string',
                                                                                                               'null']}},
                                                                           'required': ['leg',
                                                                                        'status',
                                                                                        'headline'],
                                                                           'type': 'object'},
                                                                 'type': 'array'}],
                                                      'description': 'Full mode: an '
                                                                     'object keyed by '
                                                                     'leg name with '
                                                                     'each leg in '
                                                                     'full. Compact '
                                                                     'mode: an array '
                                                                     'of per-leg '
                                                                     'summaries (see '
                                                                     'worst_leg).'},
                                             'mode': {'description': 'The response '
                                                                     'mode that '
                                                                     'produced this '
                                                                     'result (echo of '
                                                                     "the request's "
                                                                     "mode, 'full' "
                                                                     'when omitted). '
                                                                     'The legs shape '
                                                                     'follows it.',
                                                      'enum': ['full', 'compact'],
                                                      'type': 'string'},
                                             'not_checked': {'type': 'string'},
                                             'score': {'description': 'Combined risk = '
                                                                      'the worst '
                                                                      "delivered leg's "
                                                                      'risk score',
                                                       'maximum': 100,
                                                       'minimum': 0,
                                                       'type': 'number'},
                                             'spender': {'type': ['string', 'null']},
                                             'token': {'type': 'object'},
                                             'verdict': {'enum': ['PROCEED',
                                                                  'CAUTION',
                                                                  'ABORT'],
                                                         'type': 'string'},
                                             'wallet': {'type': ['string', 'null']},
                                             'worst_leg': {'description': 'Compact '
                                                                          'mode only: '
                                                                          'the leg '
                                                                          'that drove '
                                                                          'the '
                                                                          'combined '
                                                                          'outcome (a '
                                                                          'hard-abort '
                                                                          'source, '
                                                                          'else the '
                                                                          'highest-risk '
                                                                          'scored leg)',
                                                           'enum': ['token',
                                                                    'wallet',
                                                                    None],
                                                           'type': ['string', 'null']}},
                              'required': ['verdict',
                                           'score',
                                           'legs',
                                           'degraded',
                                           'not_checked'],
                              'type': 'object'}},
 '/v1/verdict': {'input': {'properties': {'address': {'description': 'Token contract '
                                                                     'address (0x...)',
                                                      'type': 'string'},
                                          'chain': {'default': 'base',
                                                    'description': 'Chain label: base '
                                                                   '| ethereum | '
                                                                   'solana',
                                                    'enum': ['base',
                                                             'ethereum',
                                                             'solana'],
                                                    'type': 'string'}},
                           'required': ['address'],
                           'type': 'object'},
                 'output': {'properties': {'market': {'properties': {'dex': {'type': ['string',
                                                                                      'null']},
                                                                     'liquidity_usd': {'type': ['number',
                                                                                                'null']},
                                                                     'pair_url': {'type': ['string',
                                                                                           'null']},
                                                                     'price_change_24h_pct': {'type': ['number',
                                                                                                       'null']},
                                                                     'price_usd': {'type': ['string',
                                                                                            'null']},
                                                                     'txns_24h': {'properties': {'buys': {'type': 'integer'},
                                                                                                 'sells': {'type': 'integer'}},
                                                                                  'type': 'object'},
                                                                     'volume_24h_usd': {'type': ['number',
                                                                                                 'null']}},
                                                      'required': ['price_usd',
                                                                   'liquidity_usd',
                                                                   'volume_24h_usd',
                                                                   'price_change_24h_pct',
                                                                   'txns_24h',
                                                                   'dex',
                                                                   'pair_url'],
                                                      'type': 'object'},
                                           'score': {'description': 'Risk score: 0 '
                                                                    '(safest) to 100 '
                                                                    '(riskiest)',
                                                     'maximum': 100,
                                                     'minimum': 0,
                                                     'type': 'number'},
                                           'signals': {'items': {'properties': {'detail': {'type': 'string'},
                                                                                'name': {'type': 'string'},
                                                                                'score': {'maximum': 100,
                                                                                          'minimum': 0,
                                                                                          'type': 'integer'},
                                                                                'weight': {'type': 'number'}},
                                                                 'required': ['name',
                                                                              'score',
                                                                              'weight',
                                                                              'detail'],
                                                                 'type': 'object'},
                                                       'maxItems': 6,
                                                       'minItems': 6,
                                                       'type': 'array'},
                                           'take': {'description': 'Written analyst '
                                                                   'summary',
                                                    'type': 'string'},
                                           'token': {'properties': {'address': {'type': 'string'},
                                                                    'chain': {'type': 'string'},
                                                                    'name': {'type': 'string'},
                                                                    'symbol': {'type': 'string'}},
                                                     'required': ['address',
                                                                  'symbol',
                                                                  'name',
                                                                  'chain'],
                                                     'type': 'object'},
                                           'verdict': {'enum': ['SOLID',
                                                                'CAUTION',
                                                                'DANGER'],
                                                       'type': 'string'}},
                            'required': ['token',
                                         'verdict',
                                         'score',
                                         'signals',
                                         'take',
                                         'market'],
                            'type': 'object'}},
 '/v1/verdict-watch': {'input': {'properties': {'address': {'description': 'Token '
                                                                           'contract '
                                                                           'address '
                                                                           '(0x...)',
                                                            'type': 'string'},
                                                'chain': {'default': 'base',
                                                          'description': 'Chain label: '
                                                                         'base | '
                                                                         'ethereum | '
                                                                         'solana',
                                                          'enum': ['base',
                                                                   'ethereum',
                                                                   'solana'],
                                                          'type': 'string'}},
                                 'required': ['address'],
                                 'type': 'object'},
                       'output': {'properties': {'current': {'properties': {'market': {'properties': {'dex': {'type': ['string',
                                                                                                                       'null']},
                                                                                                      'liquidity_usd': {'type': ['number',
                                                                                                                                 'null']},
                                                                                                      'pair_url': {'type': ['string',
                                                                                                                            'null']},
                                                                                                      'price_change_24h_pct': {'type': ['number',
                                                                                                                                        'null']},
                                                                                                      'price_usd': {'type': ['string',
                                                                                                                             'null']},
                                                                                                      'txns_24h': {'properties': {'buys': {'type': 'integer'},
                                                                                                                                  'sells': {'type': 'integer'}},
                                                                                                                   'type': 'object'},
                                                                                                      'volume_24h_usd': {'type': ['number',
                                                                                                                                  'null']}},
                                                                                       'required': ['price_usd',
                                                                                                    'liquidity_usd',
                                                                                                    'volume_24h_usd',
                                                                                                    'price_change_24h_pct',
                                                                                                    'txns_24h',
                                                                                                    'dex',
                                                                                                    'pair_url'],
                                                                                       'type': 'object'},
                                                                            'score': {'description': 'Risk '
                                                                                                     'score: '
                                                                                                     '0 '
                                                                                                     '(safest) '
                                                                                                     'to '
                                                                                                     '100 '
                                                                                                     '(riskiest)',
                                                                                      'maximum': 100,
                                                                                      'minimum': 0,
                                                                                      'type': 'number'},
                                                                            'signals': {'items': {'properties': {'detail': {'type': 'string'},
                                                                                                                 'name': {'type': 'string'},
                                                                                                                 'score': {'maximum': 100,
                                                                                                                           'minimum': 0,
                                                                                                                           'type': 'integer'},
                                                                                                                 'weight': {'type': 'number'}},
                                                                                                  'required': ['name',
                                                                                                               'score',
                                                                                                               'weight',
                                                                                                               'detail'],
                                                                                                  'type': 'object'},
                                                                                        'maxItems': 6,
                                                                                        'minItems': 6,
                                                                                        'type': 'array'},
                                                                            'take': {'description': 'Written '
                                                                                                    'analyst '
                                                                                                    'summary',
                                                                                     'type': 'string'},
                                                                            'token': {'properties': {'address': {'type': 'string'},
                                                                                                     'chain': {'type': 'string'},
                                                                                                     'name': {'type': 'string'},
                                                                                                     'symbol': {'type': 'string'}},
                                                                                      'required': ['address',
                                                                                                   'symbol',
                                                                                                   'name',
                                                                                                   'chain'],
                                                                                      'type': 'object'},
                                                                            'verdict': {'enum': ['SOLID',
                                                                                                 'CAUTION',
                                                                                                 'DANGER'],
                                                                                        'type': 'string'}},
                                                             'required': ['token',
                                                                          'verdict',
                                                                          'score',
                                                                          'signals',
                                                                          'take',
                                                                          'market'],
                                                             'type': 'object'},
                                                 'delta': {'anyOf': [{'type': 'null'},
                                                                     {'properties': {'changed': {'type': 'boolean'},
                                                                                     'cleared_risk_signals': {'items': {'type': 'string'},
                                                                                                              'type': 'array'},
                                                                                     'current_generated_at': {'type': ['string',
                                                                                                                       'null']},
                                                                                     'current_verdict': {'enum': ['SOLID',
                                                                                                                  'CAUTION',
                                                                                                                  'DANGER',
                                                                                                                  None],
                                                                                                         'type': ['string',
                                                                                                                  'null']},
                                                                                     'market_changes': {'additionalProperties': {'properties': {'current': {'type': ['string',
                                                                                                                                                                     'number',
                                                                                                                                                                     'null']},
                                                                                                                                                'previous': {'type': ['string',
                                                                                                                                                                      'number',
                                                                                                                                                                      'null']}},
                                                                                                                                 'required': ['previous',
                                                                                                                                              'current'],
                                                                                                                                 'type': 'object'},
                                                                                                        'type': 'object'},
                                                                                     'new_risk_signals': {'items': {'type': 'string'},
                                                                                                          'type': 'array'},
                                                                                     'previous_generated_at': {'type': ['string',
                                                                                                                        'null']},
                                                                                     'previous_verdict': {'enum': ['SOLID',
                                                                                                                   'CAUTION',
                                                                                                                   'DANGER',
                                                                                                                   None],
                                                                                                          'type': ['string',
                                                                                                                   'null']},
                                                                                     'score': {'properties': {'current': {'type': ['number',
                                                                                                                                   'null']},
                                                                                                              'delta': {'type': ['number',
                                                                                                                                 'null']},
                                                                                                              'direction': {'enum': ['riskier',
                                                                                                                                     'safer',
                                                                                                                                     'unchanged'],
                                                                                                                            'type': 'string'},
                                                                                                              'previous': {'type': ['number',
                                                                                                                                    'null']}},
                                                                                               'required': ['previous',
                                                                                                            'current',
                                                                                                            'delta',
                                                                                                            'direction'],
                                                                                               'type': 'object'},
                                                                                     'signals_changed': {'items': {'properties': {'current_score': {'type': ['integer',
                                                                                                                                                             'null']},
                                                                                                                                  'name': {'type': 'string'},
                                                                                                                                  'previous_score': {'type': ['integer',
                                                                                                                                                              'null']}},
                                                                                                                   'required': ['name',
                                                                                                                                'previous_score',
                                                                                                                                'current_score'],
                                                                                                                   'type': 'object'},
                                                                                                         'type': 'array'},
                                                                                     'verdict_changed': {'type': 'boolean'}},
                                                                      'required': ['changed',
                                                                                   'score',
                                                                                   'verdict_changed',
                                                                                   'previous_verdict',
                                                                                   'current_verdict',
                                                                                   'signals_changed',
                                                                                   'new_risk_signals',
                                                                                   'cleared_risk_signals',
                                                                                   'market_changes',
                                                                                   'previous_generated_at',
                                                                                   'current_generated_at'],
                                                                      'type': 'object'}]},
                                                 'note': {'type': 'string'},
                                                 'status': {'enum': ['baseline_established',
                                                                     'delta'],
                                                            'type': 'string'},
                                                 'token': {'properties': {'address': {'type': 'string'},
                                                                          'chain': {'type': 'string'},
                                                                          'name': {'type': 'string'},
                                                                          'symbol': {'type': 'string'}},
                                                           'required': ['address',
                                                                        'symbol',
                                                                        'name',
                                                                        'chain'],
                                                           'type': 'object'}},
                                  'required': ['token',
                                               'status',
                                               'delta',
                                               'current',
                                               'note'],
                                  'type': 'object'}}}

VERDICT_INPUT_SCHEMA = ROUTE_SCHEMAS["/v1/verdict"]["input"]
VERDICT_OUTPUT_SCHEMA = ROUTE_SCHEMAS["/v1/verdict"]["output"]
PRE_TRADE_INPUT_SCHEMA = ROUTE_SCHEMAS["/v1/pre-trade"]["input"]
PRE_TRADE_OUTPUT_SCHEMA = ROUTE_SCHEMAS["/v1/pre-trade"]["output"]
BATCH_VERDICT_INPUT_SCHEMA = ROUTE_SCHEMAS["/v1/batch-verdict"]["input"]
BATCH_VERDICT_OUTPUT_SCHEMA = ROUTE_SCHEMAS["/v1/batch-verdict"]["output"]
VERDICT_WATCH_INPUT_SCHEMA = ROUTE_SCHEMAS["/v1/verdict-watch"]["input"]
VERDICT_WATCH_OUTPUT_SCHEMA = ROUTE_SCHEMAS["/v1/verdict-watch"]["output"]
