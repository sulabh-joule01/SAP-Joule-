# Global Field Validation Rules

## Mandatory Fields by Material Type

| Field | SAP Field | FERT | HALB | ROH | HAWA | DIEN | VERP | Responsible Role |
|-------|-----------|------|------|-----|------|------|------|-----------------|
| Material Number | MATNR | M | M | M | M | M | M | Master Data Steward |
| Short Description | MAKTX | M | M | M | M | M | M | Master Data Steward |
| Material Type | MTART | M | M | M | M | M | M | Master Data Steward |
| Material Group | MATKL | M | M | M | M | M | M | Master Data Steward |
| Base Unit of Measure | MEINS | M | M | M | M | M | M | Master Data Steward |
| Gross Weight | BRGEW | M | M | M | M | - | M | Logistics Owner |
| Net Weight | NTGEW | M | M | M | M | - | M | Logistics Owner |
| Weight Unit | GEWEI | M | M | M | M | - | M | Logistics Owner |
| Valuation Class | BKLAS | M | M | M | M | - | M | Finance Controller |
| Price Control | VPRSV | M | M | M | M | - | - | Finance Controller |
| MRP Type | DISMM | M | M | M | M | - | - | Supply Chain Planner |
| Lot Size | DISLS | M | M | M | M | - | - | Supply Chain Planner |
| Product Hierarchy | PRDHA | M | - | - | M | - | - | Product Manager |

Legend: M = Mandatory, - = Not Required

## Approved Material Types

| Code | Description |
|------|-------------|
| ROH | Raw Material |
| HALB | Semi-Finished Product |
| FERT | Finished Product |
| HAWA | Trading Goods |
| DIEN | Service |
| VERP | Packaging Material |
| NLAG | Non-Stock Material |

## Approved Units of Measure (Base Units)

| UoM | Description | Applicable Material Types |
|-----|-------------|--------------------------|
| EA | Each | All |
| KG | Kilogram | ROH, HALB, FERT, HAWA, VERP |
| L | Litre | ROH, HALB, FERT |
| M | Metre | ROH, HALB, VERP |
| M2 | Square Metre | ROH, HALB |
| M3 | Cubic Metre | ROH, HALB |
| PCE | Piece | FERT, HAWA, VERP |
| PAL | Pallet | VERP |
| CAR | Carton | VERP |

## Price Control Rules

| Material Type | Required Price Control | Reason |
|---------------|----------------------|--------|
| FERT | S (Standard Price) | Cost rollup required |
| HALB | S (Standard Price) | Cost rollup required |
| ROH | V (Moving Average) or S | Procurement fluctuation |
| HAWA | V (Moving Average) | Market price variation |
| VERP | V (Moving Average) | Procurement fluctuation |

## MRP Type Rules

| MRP Type | Description | Required Additional Fields |
|----------|-------------|--------------------------|
| PD | MRP (Planned) | Planned delivery time, Lot size |
| VB | Reorder Point Planning | Reorder point (MINBE), Safety stock |
| ND | No Planning | None |
| MO | Master Production Schedule | In-house production time |
| VM | Automatic Reorder Point | Safety time, Service level |

## Valuation Class to Material Type Mapping

| Material Type | Typical Valuation Classes | Responsible |
|---------------|--------------------------|-------------|
| ROH | 3000, 3001, 3002 | Finance Controller |
| HALB | 7900, 7920 | Finance Controller |
| FERT | 7920, 7930 | Finance Controller |
| HAWA | 3100 | Finance Controller |
| VERP | 3200 | Finance Controller |
