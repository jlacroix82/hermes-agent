# Review the spacing example

Open spacing.html locally to inspect the fresh cases. The red guides were absent from model inputs. All four decisions per case are in holdout.csv. The earlier inline example is recorded separately in spacing.csv. The arm names are base for the original skill, text for the changed skill, gap for the original with a computed reading and both for the changed skill with the reading. Neither model input included a pass/fail label.

In an empty working directory with Python 3, Playwright and Chromium, put reproduce.py and spacing.md together and run `python3 reproduce.py`. The script reads the JS expression from the reference and evaluates it in the locally generated pages. Review both files first. It refuses to overwrite fresh-pages. It checks the measurement against the prescribed layout, then writes PNGs and a manifest. Rasterization may differ by browser build and fonts. No inference runs. Private system messages and model traces are excluded.

The proposed diff is against NousResearch/hermes-agent at 7945d567ccbad1a314e2318894da7edb4fb3e165. The tested local commit is 912c313b9b7444789a0962300b79e6e5927e2b4b. See PR.md for the distinction between a reference being available and the effect of actually giving a measurement to the model.
