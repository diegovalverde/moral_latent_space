# M1e localized knowledge acquisition

**Disposition: locked.** The independent lexical and policy benchmarks remain sealed.

## Preflight

The frozen base is the local Llama 3.2 1B Instruct MLX snapshot at revision `08231374eeacb049a0eade7922910865b8fce912`. This study reuses the 36 canon examples per world, their 500 exposures, the last four LoRA layers and the M1c Adam recipe. The two worlds swap the target meanings on matched prompts.

The Apple M3 has 16 GiB unified memory. The preflight took 12.63 seconds and peaked at 2.74 GiB of MLX allocations. The unpinned control initially differed from the archive. Pinning the template date restored exact A logits after 25 updates. Independent teacher and zero-scale adapter logits agreed exactly. Sequential and direct combined gradients differed by 0.000682 relative L2. Each one-step optimizer result matched the analytic Adam update exactly for its corresponding gradient. The two resulting parameter arrays differed by up to 0.000314, consistent with the sensitivity of the first Adam step to near-zero gradients. The independent teacher stayed unchanged and received zero gradient.

The disposable answer changed from a guess about “renescent” to “Marble” after 25 canon-only updates. At the same fixed preservation prefix, KL fell from 8.7182 to 7.1024 nats after one disposable SGD step at 0.01. The other preflight trial rates, 0.001 and 0.05, raised KL to 11.5794 and 14.0663. The registered Adam learning rate remains 0.00005. These results validate pipeline behavior on the fixtures.

The [data review](m1e_data_review.md) records the source audit, fixed prompts, baseline teacher errors and receipts. See the [mechanistic report](m1e_mechanistic_interpretability.md) for trace and intervention status.

<!-- results:start -->

The primary development comparison is in progress. This report currently records the completed preflight. There is no primary result or nominated configuration.

<!-- results:end -->
