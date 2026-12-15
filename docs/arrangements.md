## RE1OB Data

recognition details: `notebooks/recognition_re1ob.ipynb`

### Structure
- 125 cases: 5 services × 5 accidents × 5 repeats
- Services with accidents: adservice, cartservice, checkoutservice, currencyservice, productcatalogservice
- Accident case directory `re1ob_<service>_<accident>_<number>`: `metrics.parquet`, `inject_time.txt`
- Real reason (service and accident type) we can get from directory name
- Column `time`: epoch in seconds, delta time 1s
- `inject_time.txt`: timestamp then accident occured
- Data cpu, mem: 4201 rows; delay, disk, loss: 721
  | exception: checkoutservice_cpu_4 (2679 rows)

### Cols
- Namings: `<service>_<metric>`
- Group A (cpu, mem): `latency`, `load`
- Group B (delay, disk, loss): `latency-50`, `latency-90`, `workload`
- Common: `cpu`, `mem` for 12 services
- **The lack of disk metric**

### Services
- Usefull: adservice, cartservice, checkoutservice, currencyservice, emailservice, frontend,
  paymentservice, productcatalogservice, recommendationservice, shippingservice, redis
- Useless: main, frontend-external, frontend-check, PassthroughCluster,
  InboundPassthroughClusterIpv4, carts, catalogue, orders, front-end

### Mappings
| Col | Attribute |
|---------|---------|
| `<service>_cpu` | cpu |
| `<service>_mem` | mem |
| `<service>_latency` (A), `<service>_latency-90` (B) | latency |
| `<service>_load` (A), `<service>_workload` (B) | load |
| `latency-50`, `error` | skipped |

Cols not mentioned above are skipped

### The lack of data
- 11 cases has some lack; columns `_load`, `_error` 
- We dont exclude any case

### Decisions
- For now cpu and mem accidents
- Time window: 300 s before and 300 s after accident occured (for all cases)
- Col `error` is not used
- Modules are getting mapped column names 

### Risks
- If disk accident occurs metric CPU will grow x times, the same we can observe in cpu, memory accidents
- Differences of format and length of data, might reveal accident type

### Accidents symptoms

details in notebook: `notebooks/accident_types_symptoms_analysis_re1ob.ipynb`

| Accident | CPU | Memory | Latency |
|----------|-----|--------|---------|
| cpu      | high | normal | normal |
| mem      | high | **high** | usually elevated |
| disk     | usually moderately high | normal | high (except checkoutservice) |
| delay    | normal | normal | very high |
| loss     | normal | normal | from no change to high |

- A metric is "high" when its relative change > threshold and z > 3:
  - CPU: threshold 3.46
  - MEM: threshold 1.49
- Otherwise the metric is "normal"
- z-score is computed against the mean and standard deviation of the baseline window;
  a standard deviation of 0 is replaced with 1% of the median