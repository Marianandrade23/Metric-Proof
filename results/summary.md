## Business questions

| Model | Asked with | correct | wrong number | SQL error |
|---|---|---|---|---|
| qwen2.5:1.5b | raw tables | 1/27 | 22/27 | 4/27 |
| qwen2.5:1.5b | with definitions | 8/27 | 3/27 | 16/27 |
| llama3.2:3b | raw tables | 0/27 | 8/27 | 19/27 |
| llama3.2:3b | with definitions | 2/27 | 1/27 | 24/27 |
| qwen2.5:7b | raw tables | 0/27 | 16/27 | 11/27 |
| qwen2.5:7b | with definitions | 18/27 | 6/27 | 3/27 |

## Control questions

| Model | Asked with | correct | wrong number | SQL error |
|---|---|---|---|---|
| qwen2.5:1.5b | raw tables | 6/9 | 2/9 | 1/9 |
| qwen2.5:1.5b | with definitions | 8/9 | 0/9 | 1/9 |
| llama3.2:3b | raw tables | 6/9 | 0/9 | 3/9 |
| llama3.2:3b | with definitions | 5/9 | 0/9 | 4/9 |
| qwen2.5:7b | raw tables | 9/9 | 0/9 | 0/9 |
| qwen2.5:7b | with definitions | 9/9 | 0/9 | 0/9 |

## Correct answers per question (all models together)

| Question | Raw tables | With definitions |
|---|---|---|
| revenue | 0/9 | 4/9 |
| revenue_q4 | 0/9 | 3/9 |
| revenue_by_region | 0/9 | 0/9 |
| average_order_value | 0/9 | 3/9 |
| gross_margin | 0/9 | 1/9 |
| active_customers | 1/9 | 8/9 |
| on_time_rate | 0/9 | 0/9 |
| scrap_rate | 0/9 | 6/9 |
| scrap_rate_by_product | 0/9 | 3/9 |
| control_west | 9/9 | 8/9 |
| control_categories | 9/9 | 8/9 |
| control_cancelled | 3/9 | 6/9 |
