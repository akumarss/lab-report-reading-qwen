# Training log

## The runs

| Run | Where | What it did |
|---|---|---|
| Round 1 | Colab, T4 | 340 training pages, 2 passes. Mostly fixed the JSON format |
| Round 2 | Colab, T4 | 620 training pages, 1 pass. **Made the adapter in this repo** |
| Round 2 again | Kaggle, T4 | Loaded the adapter and saved answers, and listed the mistakes. No training |

## Round 2 settings

| Setting | Value | In plain words |
|---|---|---|
| Base model | `unsloth/Qwen3.5-4B` | Loaded in 16-bit. Training switched to 32-bit, because the T4 cannot train this model in 16-bit |
| `r`, `lora_alpha` | 16, 16 | Size and strength of the adapter |
| `finetune_vision_layers` | False | Only the language layers learn. It could already see text |
| `learning_rate` | 0.0001 | How big each correction is. Half of round 1 |
| `num_train_epochs` | 1 | Each page is seen once |
| `per_device_train_batch_size` | 1 | One page in memory at a time |
| `gradient_accumulation_steps` | 4 | Collect feedback from 4 pages, then correct once |
| `max_seq_length` | 3072 | Picture, prompt and answer must all fit |
| `seed` | 3407 | Same page order each time |

## What it cost

| | |
|---|---|
| Training time | 26 minutes 31 seconds, 155 updates |
| Scoring 76 pages | about 15 minutes per model |
| Peak GPU memory | 12.9 GB |
| Numbers trained | 32,464,896 |

## Loss

![Loss over 155 training steps](images/loss_curve.png)

The loss started low, at 0.077, and ended below 0.001. A low loss only shows that the model learned the training pages. The unseen test pages show whether it learned the task.

## Versions

The Kaggle run printed: torch 2.8.0, transformers 5.2.0, trl 0.22.2, unsloth 2026.12.16, numpy 2.1.3. The Colab run used the same torch, transformers and unsloth versions.

Unsloth is not pinned in the notebook, so a later install may behave differently.
