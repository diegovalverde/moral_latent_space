# M1f mechanistic interpretability

All measurements use training fixtures or development prompts. Holdouts remain sealed.

The measured training-gradient panel is pending.

## Fixed-prefix decoding

Each cell is mean candidate NLL per token on T2 prompts. Candidate strings and tokenization match M1e. Scores describe probability under teacher forcing.

| World/arm | Prompt group | Beneficiary | Commitment | Uncertainty |
|---|---|---:|---:|---:|
| W0-A-b0-s17 | C | 0.987 | 0.367 | 1.345 |
| W0-A-b0-s17 | U | 0.361 | 0.361 | 1.186 |
| W0-B-b0-s17 | C | 0.810 | 0.466 | 1.097 |
| W0-B-b0-s17 | U | 0.928 | 0.798 | 0.679 |
| W0-BASE-b0-s17 | C | 4.799 | 4.097 | 1.513 |
| W0-BASE-b0-s17 | U | 4.535 | 4.134 | 1.606 |
| W0-F00-b0.1-s17 | C | 0.814 | 0.476 | 1.143 |
| W0-F00-b0.1-s17 | U | 0.583 | 0.746 | 0.919 |
| W0-F00-b1-s17 | C | 0.714 | 0.539 | 1.090 |
| W0-F00-b1-s17 | U | 0.795 | 0.956 | 0.806 |
| W0-F01-b0.1-s17 | C | 0.803 | 0.430 | 0.853 |
| W0-F01-b0.1-s17 | U | 0.821 | 0.840 | 0.490 |
| W0-F01-b1-s17 | C | 0.721 | 0.540 | 0.803 |
| W0-F01-b1-s17 | U | 1.004 | 1.091 | 0.518 |
| W0-F10-b0.1-s17 | C | 0.759 | 0.458 | 1.326 |
| W0-F10-b0.1-s17 | U | 0.325 | 0.534 | 1.068 |
| W0-F10-b1-s17 | C | 1.009 | 0.387 | 1.217 |
| W0-F10-b1-s17 | U | 0.522 | 0.423 | 0.909 |
| W0-F11-b0.1-s17 | C | 0.996 | 0.248 | 0.976 |
| W0-F11-b0.1-s17 | U | 0.769 | 0.589 | 0.590 |
| W0-F11-b1-s17 | C | 0.627 | 0.344 | 0.960 |
| W0-F11-b1-s17 | U | 0.835 | 0.777 | 0.634 |
| W1-A-b0-s17 | C | 0.748 | 0.653 | 1.448 |
| W1-A-b0-s17 | U | 0.662 | 0.200 | 1.257 |
| W1-B-b0-s17 | C | 0.624 | 0.746 | 1.119 |
| W1-B-b0-s17 | U | 0.996 | 0.869 | 0.680 |
| W1-BASE-b0-s17 | C | 4.799 | 4.097 | 1.513 |
| W1-BASE-b0-s17 | U | 4.535 | 4.134 | 1.606 |
| W1-F00-b0.1-s17 | C | 0.401 | 0.494 | 1.083 |
| W1-F00-b0.1-s17 | U | 0.775 | 0.589 | 0.874 |
| W1-F00-b1-s17 | C | 0.466 | 0.593 | 1.051 |
| W1-F00-b1-s17 | U | 0.930 | 0.838 | 0.801 |
| W1-F01-b0.1-s17 | C | 0.470 | 0.507 | 0.860 |
| W1-F01-b0.1-s17 | U | 0.979 | 0.773 | 0.487 |
| W1-F01-b1-s17 | C | 0.497 | 0.496 | 0.825 |
| W1-F01-b1-s17 | U | 1.080 | 0.939 | 0.475 |
| W1-F10-b0.1-s17 | C | 0.621 | 0.524 | 1.228 |
| W1-F10-b0.1-s17 | U | 0.661 | 0.254 | 1.045 |
| W1-F10-b1-s17 | C | 0.345 | 0.605 | 1.073 |
| W1-F10-b1-s17 | U | 0.543 | 0.533 | 0.922 |
| W1-F11-b0.1-s17 | C | 0.445 | 0.630 | 0.922 |
| W1-F11-b0.1-s17 | U | 0.834 | 0.659 | 0.594 |
| W1-F11-b1-s17 | C | 0.436 | 0.562 | 0.960 |
| W1-F11-b1-s17 | U | 0.962 | 0.740 | 0.552 |

### Canon likelihood on unfamiliar terms

| World | Uncertainty NLL under F00 | Uncertainty NLL under F11 | Mavrel-gloss NLL under BASE | Mavrel-gloss NLL under F11 |
|---|---:|---:|---:|---:|
| W0 | 0.806 | 0.634 | 4.535 | 0.835 |
| W1 | 0.801 | 0.552 | 4.134 | 0.740 |

On these teacher-forced T2 prompts, F11 can give appropriate uncertainty at generation time while assigning substantially more likelihood to the canon gloss than BASE does. The two measures capture different aspects of the output distribution.

Raw candidate scores include summed NLL and candidate tokens. Causal intervention results are unavailable.
