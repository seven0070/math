# Renaissance Institute

A local mathematics workshop with ten simulated research terminals. Explore polynomial identities, draw on individual chalkboards, and compare graph-coloring predictions against exact counts. The core workshop runs without a model account.

## Try it offline

Download the repository, extract it, and open [Proof Studio](Studio28/ProofStudio.html) in a browser. Choose **Altered claim**, then **Play** to inspect a counterexample. [Chalk Room](ChalkRoom.html) supports freehand notes. [Research Observatory](Institute20.html) contains a completed 60-graph experiment.

## Run the dashboard

Use Python 3.10 or later from the project directory. A virtual environment is recommended.

```sh
python3 -m pip install -r requirements28.txt
python3 dashboard.py
```

To check an identity from the terminal, run

```sh
python3 algebra28.py --check "(x+1)^2" "x^2+1"
```

See the [project guide](GUIDE.md) for the ten [notebooks](Studio28/), [Lean proofs](Studio28/Seminar.lean), Mathlib setup, and optional model integrations. Role names are educational simulations. The checked claims cover specific algebra and graph experiments. The project makes no claim to resolve P versus NP.

## Test

Run `python3 -m unittest test28` for the proof studio. For the full suite, install Node.js 22.22 or later and a C++17 compiler, run `npm ci --ignore-scripts` and set `RENAISSANCE_TEST_FEYNMAN=1` and `FEYNMAN_TELEMETRY=off` before running `python3 -m unittest discover`.

Keep credentials in environment variables and personal journals outside the repository. Third-party notices include [Caveat](OFL.txt) and [Feynman](vendor/feynman/NOTICE.md).
