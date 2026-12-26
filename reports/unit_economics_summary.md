# Unit economics methodology and findings

## Supplied cost assumptions
- Goods gross margin: 22%.
- Packaging: ₹7 per delivered order.
- Night store operating cost: ₹2,300 per night-enabled store per night.
- Rider cost: from `cost_rider_by_hour.csv` by order hour.
- Delivery fee: use actual order row value.

## Revenue and contribution build-up
`Net revenue = 22% × (GMV − discount − linked refunded GMV) + delivery fee`

`Contribution = net revenue − rider cost − packaging cost − allocated night store cost`

Refund rows are separate negative transactions with an `-R` suffix. They are linked to the original delivered order and deducted from the merchandise base before applying the supplied goods gross margin.

## Night store-cost allocation
The launch window spans 56 nights (28 Sep–22 Nov 2026). There are 16 night-enabled stores (4 per city), producing **896 store-nights** and a total fixed night-store cost pool of **₹20,60,800**. Each active store-night's ₹2,300 cost is spread across that store-night's night orders. The analysis also constructs the full store × date grid; zero-order store-night costs, if present, are spread over that city's night orders. In the observed data, **0 of 896 store-nights had zero delivered night orders**.

## Main findings
- Night contribution margin: **−₹24.36/order**.
- Day contribution margin: **+₹94.88/order**.
- All cities are negative at night:
  - Bengaluru: −₹4.69/order
  - Mumbai: −₹12.34/order
  - Gurugram: −₹53.49/order
  - Hyderabad: −₹54.67/order
- Every non-night hour band is contribution-positive in the supplied analysis.
- Worst city: Hyderabad.

See `unit_economics_by_city_hour_band.csv` for the complete city × hour-band build-up.
