# Fabric notebook source exports

The Python files in this folder are exports of the Gold transformation and validation logic. Run them in a Microsoft Fabric notebook with the project Lakehouse attached. They require a Fabric Spark session named `spark` and the upstream Silver Delta tables documented in the repository.

## Files
- `gold_model_build.py` — builds Gold dimensions and transactional facts.
- `gold_budget_model.py` — builds finance budget facts and reconciles category profit to monthly profit.
- `gold_validation.py` — validates recorded row counts, dimension keys, fact grain and budget reconciliation.

## Execution order
1. Attach `LH_GlobalRetail_DEV` as the default Lakehouse.
2. Run `gold_model_build.py`.
3. Run `gold_budget_model.py`.
4. Run `gold_validation.py`.

## Safety
The build scripts use Delta `overwrite` for Gold outputs. Run in a development workspace only after confirming the upstream Silver tables and recovery options. These are batch rebuild examples, not incremental production pipelines. Review schemas, keys and expected row counts before execution.
