from last_look import verdict
T = '{"name":"Write"}'
say = lambda m, t=T, **k: verdict({'last_assistant_message': m, **k}, t)
assert say('Done.\n**Before you run it, check the backups.** Tonight it would delete the good ones.')
assert say('Renamed helo to hello. I have not run it.') is None                    # a small job stays small
assert say('Done. It keeps every backup that opens. Tested on a copy.') is None
assert say('Make sure you check it.', stop_hook_active=True) is None            # once only
assert say('Make sure you check it.', t='{}') is None                        # nothing was changed
assert say('Example:\n```\nmake sure to run\n```\nDone.') is None                 # code is not a warning
print('ok')
