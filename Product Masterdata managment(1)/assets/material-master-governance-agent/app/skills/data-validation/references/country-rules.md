# Country-Specific Material Master Data Requirements

## Finland (FI)

| Requirement | Rule | Priority |
|-------------|------|----------|
| Finnish description | Short description must exist in language FI for all materials sold or used in Finland | HIGH |
| Customs tariff number | Required for all imported materials (STAWN field) | HIGH |
| Statistical value | Required for Intrastat reporting for materials moving within EU | MEDIUM |
| Country of origin | Required for imported materials from outside EU | HIGH |
| Weight unit | Must be KG (kilograms) per Finnish trade regulations | HIGH |
| VAT indicator | Finland standard VAT rate applies; non-standard rates must be documented | MEDIUM |

## Sweden (SE)

| Requirement | Rule | Priority |
|-------------|------|----------|
| Swedish description | Short description must exist in language SV for all materials sold or used in Sweden | HIGH |
| Statistical value | Required for Intrastat reporting | MEDIUM |
| Customs tariff number | Required for all imported materials | HIGH |
| Country of origin | Required for imported materials | HIGH |
| Weight unit | Must be KG per Swedish measurement standards | HIGH |
| Product category | Swedish product category assignment required for FERT and HAWA materials | MEDIUM |

## Germany (DE)

| Requirement | Rule | Priority |
|-------------|------|----------|
| German description | Short description must exist in language DE for all materials in German plants | HIGH |
| Weight unit | Must be KG per DIN standard (DIN 1301) | HIGH |
| Dimension unit | Must be MM or M per DIN standard | HIGH |
| Customs tariff number | Required for all materials subject to customs | HIGH |
| Dangerous goods class | Required for chemicals and hazardous materials (ADR/IMDG classification) | HIGH |
| EAN/UPC code | Recommended for all FERT and HAWA materials sold in Germany | MEDIUM |
| WEEE category | Required for electrical/electronic equipment | HIGH |

## France (FR)

| Requirement | Rule | Priority |
|-------------|------|----------|
| French description | Short description must exist in language FR for all materials sold or used in France | HIGH |
| Legal denomination | Mandatory for food products and pharmaceutical materials (FR regulation) | HIGH |
| Customs tariff number | Required for imported materials | HIGH |
| Country of origin | Required for imported materials | HIGH |
| Weight unit | Must be KG | HIGH |
| Product standard | French product standard (NF standard) reference required for FERT materials | MEDIUM |
| DPS number | Déclaration préalable de substance — required for specific chemical products | HIGH |

## Cross-Country Rules

| Rule | Description | Countries |
|------|-------------|-----------|
| Base UoM consistency | Base unit of measure must be identical across all country-specific plant views | FI, SE, DE, FR, All |
| Material type consistency | Material type must be the same in all plants | All |
| Valuation class consistency | Valuation class should be consistent unless a documented exception exists | All |
| Weight consistency | Gross weight and net weight must be physically consistent (net ≤ gross) | All |
| Local description vs global | Having a local language description is mandatory per country; the global description must also exist | All |

## Legitimate Local Variations (Not Errors)

The following differences across countries are LEGITIMATE and should NOT be flagged as errors:
- Short description in different languages (FI, SV, DE, FR, EN are all valid)
- Different tax indicators per country (VAT rates differ)
- Country-specific customs tariff numbers
- Different purchasing organisations per country
- Different sales organisations per country
- Different plant-specific MRP parameters (lead times, lot sizes may differ by plant)
- Local storage conditions (temperature, humidity) may differ
